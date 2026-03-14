# n8n AI 秘書系統 — 技術文件

---

## 1. 基礎設施

### 1.1 運行環境

| 項目 | 值 |
|------|-----|
| 作業系統 | Windows 10 / 11 |
| n8n 運行方式 | 直接在 Windows 本機執行（Node.js，非 Docker） |
| Discord Bot 運行方式 | 本機 Python 程序（PowerShell 或命令提示字元） |

### 1.2 n8n Instance

| 項目 | 值 |
|------|-----|
| URL | `http://localhost:5678` |
| 版本 | 建議 2.9.0 以上 |
| 資料路徑 | `%USERPROFILE%\.n8n\`（含 SQLite 資料庫與設定） |

**安裝與啟動：**

```powershell
# 方式 A：免安裝（npx）
npx n8n

# 方式 B：全域安裝（建議）
npm install -g n8n
n8n start
```

> **前置需求：** 需先安裝 [Node.js](https://nodejs.org/) v18 以上。

#### API 認證

n8n 本機版可在 **Settings → n8n API** 產生 REST API Key，用於程式化管理 workflow。

#### REST API 範例

```powershell
# 列出所有 WF（PowerShell）
Invoke-RestMethod -Uri "http://localhost:5678/api/v1/workflows" `
  -Headers @{"X-N8N-API-KEY" = "<your-api-key>"}

# 啟用 WF
Invoke-RestMethod -Method Post `
  -Uri "http://localhost:5678/api/v1/workflows/<id>/activate" `
  -Headers @{"X-N8N-API-KEY" = "<your-api-key>"}
```

---

## 2. Discord 設定

### 2.1 Discord Bot

| 項目 | 值 |
|------|-----|
| Token | [REDACTED] |
| 程式碼 | `discord_bot.py`（已包含在本模板） |
| 運行方式（Windows） | `python discord_bot.py`（PowerShell 或命令提示字元） |
| 監聽頻道 | `#秘書`（ID: [REDACTED]） |
| Webhook URL | [REDACTED_WEBHOOK_URL] |

**Bot 行為：**
- 監聽指定頻道的用戶訊息（非 Bot 發送）
- 將 `content`、`author`、`author_id`、`channel` 組成 JSON，POST 到 n8n 秘書 v2 的 webhook
- 成功時加 ✅，失敗或逾時時加 ❌

#### discord_bot.py — 檔案說明

`discord_bot.py` 是串接 Discord 與 n8n 的橋接腳本，負責把用戶在 Discord 頻道發送的訊息轉發到 n8n Webhook，再由 n8n AI Agent 處理後直接回覆。

**設計重點：**
- 使用 `discord.py` 監聽指定頻道（`CHANNEL_ID`），忽略 Bot 自身發出的訊息
- 以同步 `requests.post` 呼叫 n8n Webhook（timeout 15 秒）
- 所有設定值（token、webhook URL、channel ID）從 `.env` 讀取，不硬編碼於程式碼中

#### 本機開發環境設定

**前置需求：**
- Python 3.8+
- Discord Developer Portal 已建立 Bot，並開啟 `Message Content Intent`

**安裝步驟：**

```bash
# 1. 安裝依賴
pip install -r requirements.txt

# 2. 建立設定檔（複製範本後填入實際值）
cp .env.example .env
```

`.env` 需填入以下三個變數：

```
DISCORD_TOKEN=    # Discord Developer Portal 取得的 Bot Token
N8N_WEBHOOK_URL=  # n8n 秘書 Webhook 的完整 URL
CHANNEL_ID=       # 要監聽的 Discord 頻道 ID（需開啟開發者模式後右鍵複製）
```

**啟動：**

```bash
python discord_bot.py
```

**Windows 背景執行（讓視窗最小化持續運行）：**

```powershell
# 方式 A：直接在 PowerShell 執行，最小化視窗即可
python discord_bot.py

# 方式 B：使用 pythonw 完全無視窗執行（需安裝 Python）
Start-Process pythonw -ArgumentList "discord_bot.py" -WorkingDirectory $PWD
```

**依賴清單（`requirements.txt`）：**

```
discord.py
python-dotenv
requests
```

### 2.2 Discord 頻道

| 頻道 | ID | 用途 | 來源 WF |
|------|-----|------|---------|
| `#秘書` | [REDACTED] | 與 AI 秘書互動 | 秘書 v2 |
| `#行程提醒` | [REDACTED] | 晨報 + 截止追蹤 | 晨報 / 截止追蹤 |
| `#學校信箱摘要` | [REDACTED] | 每日信件摘要 | 學校信箱摘要 |
| `#系統錯誤` | [REDACTED] | WF 錯誤通知 | Error Handler |

### 2.3 Discord Webhook URLs（已遮蔽）

```
#行程提醒:
[REDACTED]

#系統錯誤:
[REDACTED]
```

---

## 3. 認證（Credentials）

所有 credential 存儲在 n8n 內部（加密），下方僅列用途與已遮蔽的識別資訊：

| 名稱 | 類型 | 用途 |
|------|------|------|
| OpenAi account | `openAiApi` | NVIDIA Build API（OpenAI-compatible），Base URL: [REDACTED] |
| Google Gemini(PaLM) Api | `googlePalmApi` | Gemini API（學校信箱摘要用） |
| Google Calendar account | `googleCalendarOAuth2Api` | Google Calendar 讀寫 |
| Google Tasks account | `googleTasksOAuth2Api` | Google Tasks 讀寫 |
| Google Sheets account | `googleSheetsOAuth2Api` | Google Sheets 記憶系統 |
| Gmail account | `gmailOAuth2` | 讀取學校信箱（Gmail） |
| Discord Bot account | `discordBotApi` | Discord Bot（發送訊息用） |
| Discord Webhook account | `discordWebhookApi` | Discord Webhook（信箱摘要用） |

＞ 所有實際 credential ID 已以 `[REDACTED]` 取代。

### NVIDIA Build API 說明

- 使用 OpenAI-compatible credential（已遮蔽）
- Base URL 設定為 `[REDACTED]`
- 當前使用模型：`nvidia/nemotron-3-super-120b-a12b`

### Google OAuth 注意事項

- 需在 [Google Cloud Console](https://console.cloud.google.com/) 建立 OAuth 2.0 用戶端 ID
- Redirect URI 設定為 `http://localhost:5678/rest/oauth2-credential/callback`
- 在 n8n UI 建立 Credential 時，點選「Connect」即可完成 OAuth 授權流程（本機 localhost 不受裸 IP 限制）

---

## 4. Google Sheets 記憶系統

| 項目 | 值 |
|------|-----|
| Spreadsheet ID | [REDACTED] |
| URL | [REDACTED] |

（其餘欄位結構與存取方式說明保留，未包含敏感值）

---

## 5. Workflow 詳細說明

（此節保留 workflow 結構、IDs 與行為說明的非敏感部分；所有實際 workflow IDs、Webhook URL、或可能洩露系統結構的敏感定位資訊已遮蔽或以通用描述取代。）

---

## 6. 系統架構圖

（架構概念保留，所有外部連線位址與 token 已遮蔽）

---

## 7. 重要注意事項與已知問題

### 7.1 lmChatOpenAi 節點的 responsesApiEnabled

**背景：** n8n 2.9.4 的 `lmChatOpenAi` 節點預設啟用 OpenAI Responses API（`/v1/responses`），但部分 LLM API（如 NVIDIA Build API）不支援此端點，需要 `responsesApiEnabled: false`。

**舊版問題（已解決）：** 過去使用 `lmChatOpenAi` **typeVersion 1.1**，該版本沒有 `responsesApiEnabled` 參數，導致 REST API 更新時將此欄位剝離，無法持久化，只能用 CLI import 繞過。

**現況（2026-03-14 修正後）：** 已升級為 **typeVersion 1.3**，`responsesApiEnabled` 是合法的節點參數，可在 UI 直接設定開關。REST API 更新時不再被剝離，CLI import 限制已解除。

> ⚠️ **注意：** 若未來再次降版或建立新的 Chat Model 節點，請確認使用 typeVersion ≥ 1.3，並在 UI 的「Responses API」開關確認為 **關閉（false）**。若用 typeVersion 1.1 建立，REST API 無法保留此設定，需改回 CLI import 流程。

### 7.2 Webhook 必須包含 webhookId

n8n 的 Webhook 節點需要 `webhookId` 欄位才能在 production 模式下正確註冊。如果缺少此欄位，webhook URL 會返回 404。

### 7.3 Google Sheets 原生 tool 命名規則

AI Agent 掛載的 Google Sheets 原生 tool，其 **display name 就是 tool name**，必須：
- 只能包含英文字母、數字、底線
- 不能以數字開頭
- 不能包含空格、破折號等特殊字元

另外建議：
- 名稱直接對應用途，例如 `read_class_schedule`、`read_user_preferences`、`save_conversation_summary`
- 優先使用 Google Sheets 原生 node / tool 的欄位設定，不要退回用 HTTP Request 或 webhook 手動打 Sheets API

### 7.4 Window Buffer Memory 的 sessionIdType

使用 `sessionIdType: "customKey"` + `sessionKey: "={{ $json.body.author_id }}"` 來按用戶隔離對話記憶。不能用 `sessionIdType: "fromInput"`，因為它會忽略自訂的 sessionKey。

### 7.5 Google OAuth Redirect URI

Google Cloud Console 的 OAuth redirect URI 不允許使用裸 IP 位址。解決方法是在本機 n8n（localhost:5678）上建立 credential，完成 OAuth 後匯出匯入到 production 主機。

### 7.6 REST API 更新 WF 時的欄位限制

PUT `/api/v1/workflows/{id}` 只接受這些欄位：
```json
{"name": "...", "nodes": [...], "connections": {...}, "settings": {...}}
```
不能包含 `active`、`staticData`、`id`、`createdAt` 等只讀欄位，否則會報錯。

---

## 8. 常用操作指南

### 8.1 啟動 / 停止 n8n

```powershell
# 啟動
n8n start

# 或指定資料目錄
$env:N8N_USER_FOLDER = "C:\your\custom\path"; n8n start
```

停止：在 PowerShell 視窗按 `Ctrl+C`。

### 8.2 查看 n8n 資料位置

```powershell
# 預設資料目錄（含 workflow、credentials、SQLite DB）
explorer $env:USERPROFILE\.n8n
```

### 8.3 備份與還原

```powershell
# 備份（複製整個 .n8n 資料夾即可）
Copy-Item "$env:USERPROFILE\.n8n" "C:\backup\n8n-backup" -Recurse

# 還原
Copy-Item "C:\backup\n8n-backup" "$env:USERPROFILE\.n8n" -Recurse -Force
```

### 8.4 重啟 Discord Bot

```powershell
# 停止：在執行 Bot 的視窗按 Ctrl+C
# 重新啟動
python discord_bot.py
```

### 8.5 升級 n8n

```powershell
npm update -g n8n
```

---

## 9. 可選的未來優化

- 學校信箱摘要 WF → 加入 urgency 分級（high/medium/low）和 needs_reply 標記
- 記憶系統 → AI Agent 讀取歷史對話摘要來個人化回應

---