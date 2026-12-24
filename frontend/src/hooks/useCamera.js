import { useCallback, useEffect, useRef, useState } from 'react'
import { useApp } from '../lib/AppContext'

const MESSAGES = {
  NotAllowedError: 'Camera permission was denied. Allow access in the browser, or use image upload or demo mode.',
  NotFoundError: 'No camera was found. Use image upload or demo mode.',
  NotReadableError: 'The camera is in use by another application.',
}

export function useCamera(onLost) {
  const { settings, setCameraActive } = useApp()
  const videoRef = useRef(null)
  const streamRef = useRef(null)
  const lostRef = useRef(onLost)
  const wantedRef = useRef(false)
  const [active, setActive] = useState(false)
  const [error, setError] = useState(null)
  lostRef.current = onLost

  const stop = useCallback(() => {
    wantedRef.current = false
    streamRef.current?.getTracks().forEach((track) => track.stop())
    streamRef.current = null
    if (videoRef.current) videoRef.current.srcObject = null
    setActive(false)
    setCameraActive(false)
  }, [setCameraActive])

  const start = useCallback(async () => {
    setError(null)
    wantedRef.current = true
    try {
      if (!navigator.mediaDevices?.getUserMedia) throw new Error('unsupported')
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: settings.camera_facing, width: { ideal: 1280 } }, audio: false,
      })
      if (!wantedRef.current) { // stopped or left the page while the prompt was open
        stream.getTracks().forEach((track) => track.stop())
        return false
      }
      streamRef.current = stream
      stream.getVideoTracks()[0].addEventListener('ended', () => {
        stop()
        setError('Camera disconnected. Detection has stopped.')
        lostRef.current?.()
      })
      videoRef.current.srcObject = stream
      await videoRef.current.play()
      setActive(true)
      setCameraActive(true)
      return true
    } catch (cause) {
      stop()
      setError(MESSAGES[cause.name] ?? 'This browser cannot open a camera here. Use localhost or HTTPS.')
      return false
    }
  }, [settings.camera_facing, setCameraActive, stop])

  const capture = useCallback(() => new Promise((resolve) => {
    const video = videoRef.current
    if (!video?.videoWidth || video.readyState < 2) return resolve(null)
    const scale = Math.min(1, 960 / video.videoWidth)
    const canvas = document.createElement('canvas')
    canvas.width = Math.round(video.videoWidth * scale)
    canvas.height = Math.round(video.videoHeight * scale)
    canvas.getContext('2d').drawImage(video, 0, 0, canvas.width, canvas.height)
    canvas.toBlob(resolve, 'image/jpeg', 0.8)
  }), [])

  useEffect(() => stop, [stop])
  return { videoRef, active, error, start, stop, capture }
}
