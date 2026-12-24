import { useCallback, useEffect, useRef, useState } from 'react'
import { errorMessage, newSessionId, postImage } from '../lib/api'

const STALL_MS = 6000

/** Sends one frame at a time (REST or WebSocket) and reports failures so the UI can fail safe. */
export function useFrameLoop({ capture, onResult, onFailure, interval, path = '/detection/frame', transport = 'rest' }) {
  const [running, setRunning] = useState(false)
  const [error, setError] = useState(null)
  const run = useRef(0)
  const socketRef = useRef(null)
  const watchdog = useRef(null)
  const callbacks = useRef({})
  callbacks.current = { capture, onResult, onFailure }

  const stop = useCallback(() => {
    run.current += 1
    clearInterval(watchdog.current)
    socketRef.current?.close()
    socketRef.current = null
    setRunning(false)
  }, [])

  const start = useCallback(() => {
    stop()
    const id = run.current
    const session = newSessionId()
    let failures = 0
    let warned = false
    let lastSuccess = performance.now()
    setError(null)
    setRunning(true)

    const warnOnce = () => {
      if (warned) return
      warned = true
      callbacks.current.onFailure?.()
    }
    // A request that hangs raises no error, so silence itself has to be detected.
    watchdog.current = setInterval(() => {
      if (performance.now() - lastSuccess < Math.max(STALL_MS, interval * 3)) return
      setError('No result from the backend for several seconds.')
      warnOnce()
    }, 1000)

    const openSocket = () => new Promise((resolve, reject) => {
      const protocol = location.protocol === 'https:' ? 'wss' : 'ws'
      const socket = new WebSocket(`${protocol}://${location.host}/ws/detection?session_id=${session}`)
      socket.onopen = () => resolve(socket)
      socket.onerror = () => reject(new Error('WebSocket connection failed'))
      socketRef.current = socket
    })

    const viaSocket = async (blob) => {
      if (socketRef.current?.readyState !== WebSocket.OPEN) await openSocket()
      const socket = socketRef.current
      return new Promise((resolve, reject) => {
        const timer = setTimeout(() => { socket.close(); reject(new Error('Backend did not reply')) }, 10000)
        socket.onmessage = (event) => {
          clearTimeout(timer)
          const data = JSON.parse(event.data)
          if (data.error) reject(new Error(data.error))
          else resolve(data)
        }
        socket.onclose = () => { clearTimeout(timer); reject(new Error('WebSocket closed')) }
        socket.send(blob)
      })
    }

    const tick = async () => {
      if (run.current !== id) return
      const began = performance.now()
      try {
        const blob = await callbacks.current.capture()
        if (!blob) throw new Error('No video frame available')
        const result = transport === 'websocket'
          ? await viaSocket(blob)
          : await postImage(path, blob, { session_id: session }, 10000)
        if (run.current !== id) return
        failures = 0
        warned = false
        lastSuccess = performance.now()
        setError(null)
        callbacks.current.onResult(result)
      } catch (cause) {
        if (run.current !== id) return
        failures += 1
        setError(errorMessage(cause))
        if (failures >= 3) warnOnce()
      }
      const wait = Math.max(0, interval - (performance.now() - began))
      setTimeout(tick, failures ? Math.max(wait, 1500) : wait)
    }
    tick()
  }, [interval, path, stop, transport])

  useEffect(() => stop, [stop])
  return { running, error, start, stop }
}
