# GlassHouse AI Panel MCP server

Lets an AI agent such as Claude Code, Codex or Cursor manage your company's API keys in the [GlassHouse AI Panel](https://panel.glasshouse.com.tr). It is one Python file that runs on your own computer and works with your own rights.

[Türkçe](#türkçe)

## Set up

1. Install [uv](https://docs.astral.sh/uv/).
2. In the panel, open **Profile**, **Access tokens** and create a token. It is shown once. Choose "Read only" unless the agent should also change API keys.
3. Download the server.

   ```sh
   curl -fO https://panel.glasshouse.com.tr/mcp/glasshouse_panel_mcp.py
   ```

4. Add it to your tool, with your token in place of `ghai_pat_...`.

   **Claude Code**

   ```sh
   claude mcp add glasshouse-panel --env GLASSHOUSE_PANEL_TOKEN=ghai_pat_... -- uv run --script "$PWD/glasshouse_panel_mcp.py"
   ```

   **Codex**

   ```sh
   codex mcp add glasshouse-panel --env GLASSHOUSE_PANEL_TOKEN=ghai_pat_... -- uv run --script "$PWD/glasshouse_panel_mcp.py"
   ```

   **Cursor**, in `~/.cursor/mcp.json`

   ```json
   {
     "mcpServers": {
       "glasshouse-panel": {
         "command": "uv",
         "args": ["run", "--script", "/path/to/glasshouse_panel_mcp.py"],
         "env": { "GLASSHOUSE_PANEL_TOKEN": "ghai_pat_..." }
       }
     }
   }
   ```

## Tools

| Tool | What it does | Token |
|---|---|---|
| `list_teams` | Teams with budget and spend | Read only |
| `list_api_keys` | A team's API keys, never their values | Read only |
| `list_models` | Models with prices and limits | Read only |
| `get_usage_summary` | This month's budget and spend | Read only |
| `get_usage_history` | Daily spend, tokens and requests | Read only |
| `create_api_key` | Creates a key and saves it to a file on your computer | Read and change |
| `update_api_key` | Changes a key's budget, models or expiry | Read and change |
| `delete_api_key` | Deletes a key for good | Read and change |

## Settings

| Variable | Default |
|---|---|
| `GLASSHOUSE_PANEL_TOKEN` | Required |
| `GLASSHOUSE_PANEL_URL` | `https://panel.glasshouse.com.tr` |
| `GLASSHOUSE_KEY_DIR` | `~/.glasshouse/keys` |

## Security

- Keep a token as safe as a password. If it leaks, revoke it on your Profile page.
- A new API key is written to a file that only you can read. The agent gets the file's path, not the key.
- A token opens only what the tools above need. Payments, people and company settings stay closed.

## Türkçe

Claude Code, Codex veya Cursor gibi bir yapay zekâ ajanının şirketinizin API anahtarlarını GlassHouse AI Paneli'nde yönetmesini sağlar. Kendi bilgisayarınızda ve sizin yetkilerinizle çalışan tek bir Python dosyasıdır.

1. [uv](https://docs.astral.sh/uv/) aracını kurun.
2. Panelde **Profil**, **Erişim belirteçleri** bölümünde bir belirteç oluşturun. Belirteç yalnızca bir kez gösterilir. Ajanın API anahtarlarını değiştirmesi gerekmiyorsa "Yalnız okuma" yetkisini seçin.
3. Yukarıdaki komutla dosyayı indirin ve kullandığınız araca ait bölümü uygulayın. `ghai_pat_...` yerine kendi belirtecinizi yazın.

Yeni API anahtarı, ana dizininizdeki `.glasshouse/keys` klasörüne kaydedilir ve konuşmaya yazılmaz. Belirtecinizi bir şifre gibi saklayın. Başkasının eline geçerse Profil sayfanızdan iptal edin.
