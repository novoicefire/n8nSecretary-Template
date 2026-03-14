# n8n AI 秘書系統 — 模板使用說明

本資料夾包含完整的 n8n AI 秘書系統模板，可在 Windows 本機上直接運行。

---

## 包含內容

| 檔案 | 說明 |
|------|------|
| `秘書v2.json` | 核心 AI Agent，處理 Discord 訊息、行程、任務、記憶 |
| `每日晨報.json` | 每天早上整合課表、行程、任務並推送 Discord |
| `截止日期追蹤.json` | 每天兩次追蹤 3 天內到期任務並推送提醒 |
| `學校信箱摘要.json` | 每天下午讀取 Gmail 未讀信並摘要 |
| `Error Handler.json` | 接收所有 workflow 錯誤並推送到 Discord |
| `System Health Webhook 勿刪.json` | 提供外部監控用的健康檢查端點 |
| `discord_bot.py` | Discord Bot，橋接 Discord 訊息到 n8n |
| `.env.example` | Discord Bot 環境變數範本 |
| `requirements.txt` | Python 依賴清單 |
| `SYSTEM-DOC_public.md` | 完整技術說明文件 |

---

## 前置需求

- **n8n**：v2.9.0 以上，建議直接用 `npx n8n` 或安裝 `n8n` 全域套件（詳見下方）
- **Python 3.8+**：用於執行 Discord Bot
- **Discord Bot**：在 [Discord Developer Portal](https://discord.com/developers/applications) 建立，需開啟 `Message Content Intent`
- **Google 帳號**：需授權 Google Calendar、Google Tasks、Google Sheets、Gmail

---

## 步驟一：啟動 n8n

### 方式 A：npx（免安裝，適合快速試用）

```powershell
npx n8n
```

### 方式 B：全域安裝（建議長期使用）

```powershell
npm install -g n8n
n8n start
```

n8n 啟動後開啟瀏覽器進入 `http://localhost:5678`，完成帳號設定。

> 資料預設存放於 `%USERPROFILE%\.n8n\`

---

## 步驟二：建立 Credentials（憑證）

在 n8n UI 的 **Settings → Credentials** 依序建立以下憑證：

| 憑證名稱（自訂） | 類型 | 說明 |
|---|---|---|
| OpenAi account | `OpenAI API` | 若使用 NVIDIA Build API 或其他 OpenAI-compatible API，Base URL 填對應網址；若用 OpenAI 原生則直接填 API Key |
| Google Calendar account | `Google Calendar OAuth2 API` | 授權 Google Calendar 讀寫 |
| Google Tasks account | `Google Tasks OAuth2 API` | 授權 Google Tasks 讀寫 |
| Google Sheets account | `Google Sheets OAuth2 API` | 授權 Google Sheets 讀寫 |
| Gmail account | `Gmail OAuth2 API` | 授權讀取 Gmail（信箱摘要用） |
| Google Gemini(PaLM) Api | `Google PaLM API` | Gemini API Key（信箱摘要 LLM 用） |
| Discord Bot account | `Discord Bot API` | Discord Bot Token |
| Discord Webhook account | `Discord Webhook API` | 用於發送通知到 Discord 頻道（Webhook URL） |

---

## 步驟三：準備 Google Sheets

1. 在 Google Drive 新增一份 Spreadsheet
2. 依序建立以下 Sheet（分頁）：

| Sheet 名稱 | 欄位（依序） |
|---|---|
| `用戶偏好` | 項目、值、備註 |
| `對話摘要` | 日期、用戶訊息、秘書動作、關鍵資訊 |
| `每週課表` | 星期、開始時間、結束時間、課程名稱、教師、教室、備註 |

3. 記下試算表的 **Spreadsheet ID**（網址中 `/d/` 後方的長字串）

---

## 步驟四：匯入 Workflow

1. 在 n8n UI 點選右上角 **⊕ Add workflow → Import from file**
2. 依序匯入所有 `.json` 檔案（建議先匯入 `Error Handler.json`）
3. 匯入後每個 workflow 會顯示紅色警告，需要補填設定

---

## 步驟五：設定各 Workflow 的參數

### 所有 Workflow 共用

每個 workflow 匯入後，點選各節點補填：
- **Credential**：下拉選擇步驟二建立的對應憑證
- **Error Workflow**：在各 workflow 的 Settings 中，Error Workflow 選擇 `Error Handler`

### 秘書 v2

| 節點 | 需填值 |
|---|---|
| Send to Discord | **Channel ID**：你的 Discord `#秘書` 頻道 ID |
| Send Greeting | 同上 |
| read_class_schedule | **Spreadsheet ID**：你的試算表 ID |
| read_user_preferences | 同上 |
| save_user_preference | 同上 |
| save_conversation_summary | 同上 |

### 每日晨報 / 截止日期追蹤

| 節點 | 需填值 |
|---|---|
| Send Morning Report / Send Deadline Alert | **Channel ID**：你的 Discord `#行程提醒` 頻道 ID |
| Read Schedule（晨報） | **Spreadsheet ID** |

### Error Handler

| 節點 | 需填值 |
|---|---|
| Send Error to Discord | **Channel ID**：你的 Discord `#系統錯誤` 頻道 ID |

---

## 步驟六：取得 Discord 頻道 ID

1. Discord 桌面版 → 設定 → 進階 → 開啟**開發者模式**
2. 在目標頻道上右鍵 → **複製頻道 ID**

---

## 步驟七：啟動 Discord Bot

```powershell
# 安裝依賴
pip install -r requirements.txt

# 複製並填寫設定
copy .env.example .env
notepad .env
```

`.env` 填入：
```
DISCORD_TOKEN=你的 Discord Bot Token
N8N_WEBHOOK_URL=http://localhost:5678/webhook/discord-secretary
CHANNEL_ID=你的 Discord 頻道 ID
```

啟動：
```powershell
python discord_bot.py
```

---

## 步驟八：啟用 Workflow

在 n8n UI 中，對每個 workflow 點選右上角的啟用開關（Active）。

> **注意**：請先啟用 `Error Handler` 和 `System Health Webhook 勿刪`，再啟用其他 workflow。

---

## 常見問題

**Q：匯入 workflow 後節點顯示紅色錯誤**
A：正常現象。點選各節點，紅色欄位表示需要重新指定 Credential 或填入 Channel ID / Spreadsheet ID。

**Q：Discord Bot 發訊息後沒有反應**
A：確認 n8n 的秘書 v2 workflow 已啟用，且 `.env` 裡的 `N8N_WEBHOOK_URL` 指向正確的 n8n 位址與 webhook 路徑。

**Q：Google OAuth 授權失敗**
A：在 n8n localhost:5678 建立 credential 時，redirect URI 為 `http://localhost:5678/rest/oauth2-credential/callback`，需在 Google Cloud Console 的 OAuth 用戶端設定中加入此 URI。

**Q：n8n 關掉後資料還在嗎？**
A：是的，所有 workflow 和 credential 資料存在 `%USERPROFILE%\.n8n\database.sqlite`，重新啟動 n8n 後自動載入。
