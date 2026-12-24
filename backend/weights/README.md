# Model weights

| File | Size | Source | Licence |
|---|---|---|---|
| yolo11n.pt (included) | 5.4 MB | github.com/ultralytics/assets, release v8.3.0 | AGPL-3.0 |
| easyocr/craft_mlt_25k.pth | 79 MB | github.com/JaidedAI/EasyOCR releases | see EasyOCR (Apache-2.0 project) |
| easyocr/english_g2.pth | 14 MB | github.com/JaidedAI/EasyOCR releases | see EasyOCR |

`yolo11n.pt` SHA-256: `0ebbc80d4a7680d14987a577cd21342b65ecfd94632bd9a8da63ae6417644ee1`

The EasyOCR files are not in the ZIP. Fetch them once with `python scripts/download_models.py`
(the backend also downloads them on first start when `ALLOW_MODEL_DOWNLOAD=true`).

Loading a `.pt` file can execute code. Only use checkpoints from sources you trust.
