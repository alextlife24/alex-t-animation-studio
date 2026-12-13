# 本能服務｜Instinct Service — EP.03《沒有胃，還要試吃？｜The Taster With No Stomach》

▶ **成片下載：[Release instinct-service-ep03-v1.0.0](https://github.com/alextlife24/alex-t-animation-studio/releases/tag/instinct-service-ep03-v1.0.0)**（`ep03_no_stomach.mp4`，35.5 MB）

57.5 秒直式（1080×1920、30 fps、1725 幀）低多邊形 3D 黑色幽默短片，H.264 + AAC，英文 AI 配音，燒錄繁體中文字幕。角色、聲線、材質、燈光、字幕樣式與鏡頭語言都延續前兩集。

## 故事

同一座夜晚的森林高級餐廳吧台。黑熊先生把一碗清湯推到派崔克面前，說：「你先試吃。主廚說，這道菜需要勇氣。」派崔克回答：「那你選錯人了。先生，我沒有真正的胃。」畫面旁出現一張 2D 線稿，畫出嘴、食道和腸，胃的位置只有一個打叉的虛線空框。

收銀螢幕傳來經理的結論：「沒有胃？那你就不會飽。即日起：你是我們的專職試吃員。」托盤滑進畫面，黑熊先生說：「恭喜升職。」派崔克只是調酒師，還是一道一道用湯匙試吃：「第一道。可以接受。」「第二道。還能接受。」「第三道。我後悔一切。」空盤子越疊越高。

螢幕再跳出：「做得很好。明天試吃新菜單。」派崔克說：「我沒有胃。但我有極限。」

全片只有兩位出場與配音角色；經理只以收銀螢幕上的文字出現。完整對白與時間見 [`episodes/ep03_no_stomach/script.md`](episodes/ep03_no_stomach/script.md)。

## 生物冷知識與來源

- 鴨嘴獸沒有真正的胃：食道幾乎直接接到腸道，沒有能分泌胃酸、消化蛋白質的胃。基因體研究也發現，牠失去了多個與胃部消化相關的基因。
- 「沒有胃」不代表「不會飽」或「沒有極限」。經理的推論是錯的，派崔克在片中直接指出這點。
- 派崔克每道菜只吃一湯匙，肚子大小從頭到尾不變。
- 消化道示意圖是給觀眾看的 2D 線稿，場景裡不出現任何器官。本集不加入其他冷知識。
- 來源：
  - Australian Museum — Platypus. <https://australian.museum/learn/animals/mammals/platypus/>
  - Ordoñez, G. R. et al. (2008). Loss of genes implicated in gastric function during platypus evolution. *Genome Biology* 9:R81. doi:10.1186/gb-2008-9-5-r81

## 與 Flow 提示詞包的差異

原始的 Google Flow 分鏡提示詞包保存在 [`flow-prompt-pack.md`](flow-prompt-pack.md)。用 Blender 製作時，為了和前兩集一致，做了以下調整：

- 長度從 35–40 秒改為 57.5 秒，讓 14 句台詞、三道試吃與兩次螢幕訊息都有完整的停頓。
- 派崔克依第一集的設定，只戴紅色領結、露出棕褐色肚子，不穿襯衫或背心。黑熊先生穿海軍藍西裝、酒紅領帶、金色口袋巾。
- 場景是第一集的夜晚森林吧台，不是餐桌式的餐廳。派崔克的身分維持調酒師。

## 與前兩集的延續

- 程式、角色模型、場景與聲線設定沿用 [`ep01-no-milk`](../ep01-no-milk/) 與 [`ep02-eyes-closed`](../ep02-eyes-closed/)，沒有重建。
- 本集新增的道具寫在 `episodes/ep03_no_stomach/props.json`：瓷製清湯碗（金邊、湯面、香草葉）、湯匙、木托盤（黃銅把手）、甜點盤、亮綠色醬汁小碟、六個小盤子，以及最多 16 個的空盤堆。
- 表演系統新增的功能都是選用的，舊集數不受影響：
  - 具名握點（同一個碗可以從兩側拿）
  - 跟著頭部移動的道具
  - `mouth_open` 張嘴通道
  - 道具的關鍵影格位置、顯示與隱藏
  - 空盤堆的數量
- 鏡頭新增 OPEN3、BIO、TASTE、TASTE2、TASTE3、END3。
- 新增一般化的疊圖機制（`script.json` 的 `overlays`），本集用來畫消化道示意圖。
- 字型改為依平台挑選（`series/series.json` 的 `font_sets`）：Windows 用微軟正黑體，Linux 用 Noto Sans CJK TC。

## 資料夾內容

```
make.py                    一鍵流程：配音 → 時間軸 → 圖像 → Blender 烘焙 → 渲染 → 混音 → MP4 → 驗收
flow-prompt-pack.md        原始 Google Flow 分鏡提示詞包（原文保存）
series/                    系列共用設定（新增 font_sets）
episodes/ep03_no_stomach/
  script.json / script.md  劇本（段落、台詞、字幕、螢幕文字、資訊卡、疊圖）
  props.json               本集道具、握點與新增鏡頭
  shots.json               鏡頭表
  acting.json              表演、手部目標、道具事件、空盤數量
  sound.json               音效、環境音、靜音段落
  subtitles.zh-Hant.srt/.ass  繁體中文字幕
  assets/voice/            成片使用的 14 句配音 WAV 與 manifest（可直接重用）
src/                       程式碼
requirements.txt           Python 依賴（固定版本）
requirements-verify.txt    驗收用語音辨識依賴
.env.example               工具路徑設定範例（本專案不需要任何 API 金鑰）
```

## 製作工具與環境

| 工具 | 版本（實際使用） | 用途 |
|---|---|---|
| Blender | 5.2.1（PyPI `bpy` 模組，EEVEE） | 3D 動畫、渲染 |
| FFmpeg | 6.1.1（需含 libx264、libass、rubberband） | 合成、字幕燒錄、編碼 |
| Python | 3.13 | 配音、時間軸、混音、驗收 |
| Kokoro v1.0 | kokoro-onnx 0.6.1（Apache-2.0，本機執行） | 英文 AI 配音 |

本集在 Linux 雲端容器上製作，沒有 GPU。Blender 使用 PyPI 的 `bpy==5.2.1` 模組，透過 Mesa llvmpipe 的 EGL 以 CPU 執行 EEVEE，每幀 8 個取樣，約 25–32 秒。整集渲染約 13 小時。8 個取樣在合成 bloom 後，與第二集的 16 取樣成片看不出差別。

在 Windows 上用一般的 Blender 5.2.1 執行，步驟與第二集相同。

## 安裝與執行

安裝、模型下載與 `.env` 設定都和第二集相同（見 [`ep02-eyes-closed/README.md`](../ep02-eyes-closed/README.md)）。

```bash
pip install -r requirements.txt
python make.py ep03_no_stomach                 # 全部步驟
python make.py ep03_no_stomach --from render   # 從中途接續
```

可用的步驟依序是 `tts`、`timeline`、`graphics`、`bake`、`render`、`mix`、`compose`、`verify`。想完全重現成片的配音，可以略過 `tts`，把 `episodes/ep03_no_stomach/assets/voice/` 複製到 `build/ep03_no_stomach/voice/`。渲染中斷後可以續跑，已存在的影格會略過。

Linux 上若沒有 `blender` 執行檔，可以安裝 `bpy==5.2.1`（需 Python 3.13）和 `libegl1 libegl-mesa0 libgbm1`，再用一個小包裝腳本模擬 `blender -b … -P … -- …` 的命令列。

預覽與檢查：

```bash
blender -b --factory-startup -P src/blender/main.py -- ep03_no_stomach stills 12.0,33.5,52.0 --pct 40
blender -b --factory-startup -P src/blender/main.py -- ep03_no_stomach probe --step 0.1
```

`probe` 逐時檢查以下項目：

- 手是否碰得到 IK 目標
- 道具與手是否陷進吧台
- 試吃時湯匙到嘴巴的距離

## 驗收結果（成片）

`verify.py` 21 項檢查中 20 項通過，唯一沒有執行的是語音辨識：

- H.264 High、1080×1920、固定 30 fps、正好 1725 幀；影像、音訊與容器皆為 57.500 秒；AAC 48 kHz 立體聲；完整解碼無錯誤。
- −16.3 LUFS，真峰值 −1.82 dBTP。18.5–20.1 秒的刻意沉默比對白低 25 dB。
- 每句黑熊先生的音高（107–115 Hz）都低於派崔克（121–180 Hz），聲線沒有互換；沒有截斷或重疊；只有兩位說話角色。
  - 有兩句原本落在對方的範圍附近，用 `script.json` 的 `pitch_adjust` 微調音高，長度不變：L01 −0.6 半音、L04 +1.2 半音。
- 字幕文字與劇本一致、只用繁體字、最多兩行，最寬一行 744 px，在 900 px 安全範圍內。
- **未驗證：** 製作環境連不到 huggingface.co，無法下載 Whisper 模型，所以「每句台詞在預定時間被完整聽到」這項沒有跑。可以在能連線的環境執行 `python src/verify.py ep03_no_stomach` 補驗。

另以 `probe` 每 0.1 秒檢查：

- 手都碰得到目標。
- 道具沒有陷進吧台。
- 試吃時湯匙停在嘴喙前約 6.5 cm。

## 已知限制

- 嘴型依配音音量開合，不是逐音素對嘴；音樂、環境音與音效全部由程式合成。
- 試吃時湯匙停在嘴喙前約 6.5 cm，沒有真的伸進嘴裡，因為低多邊形嘴喙沒有口腔內部。
- 托盤上的料理是簡化的幾何形狀（圓頂、方塊、捲），用顏色區分。
- 雙手靜止時，指爪會輕觸吧台表面，與前兩集相同。
