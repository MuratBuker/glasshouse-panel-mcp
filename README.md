# GlassHouse AI Paneli MCP sunucusu

Claude Code, Codex veya Cursor gibi bir yapay zekâ ajanının, şirketinizin API anahtarlarını [GlassHouse AI Paneli](https://panel.glasshouse.com.tr)'nde yönetmesini sağlar. Kendi bilgisayarınızda ve sizin yetkilerinizle çalışan tek bir Python dosyasıdır.

## Kurulum

1. [uv](https://docs.astral.sh/uv/) aracını kurun.
2. Panelde **Profil** sayfasını açın ve **Erişim belirteçleri** bölümünde bir belirteç oluşturun. Belirteç yalnızca bir kez gösterilir. Ajanın API anahtarlarını değiştirmesi gerekmiyorsa "Yalnız okuma" yetkisini seçin.
3. Sunucu dosyasını indirin.

   ```sh
   curl -fO https://panel.glasshouse.com.tr/mcp/glasshouse_panel_mcp.py
   ```

4. Sunucuyu kullandığınız araca ekleyin. `ghai_pat_...` yerine kendi belirtecinizi yazın.

   **Claude Code**

   ```sh
   claude mcp add glasshouse-panel --env GLASSHOUSE_PANEL_TOKEN=ghai_pat_... -- uv run --script "$PWD/glasshouse_panel_mcp.py"
   ```

   **Codex**

   ```sh
   codex mcp add glasshouse-panel --env GLASSHOUSE_PANEL_TOKEN=ghai_pat_... -- uv run --script "$PWD/glasshouse_panel_mcp.py"
   ```

   **Cursor** için `~/.cursor/mcp.json` dosyası

   ```json
   {
     "mcpServers": {
       "glasshouse-panel": {
         "command": "uv",
         "args": ["run", "--script", "/dosyanin/yolu/glasshouse_panel_mcp.py"],
         "env": { "GLASSHOUSE_PANEL_TOKEN": "ghai_pat_..." }
       }
     }
   }
   ```

## Araçlar

| Araç | Ne yapar | Gereken yetki |
|---|---|---|
| `list_teams` | Takımları bütçe ve harcamalarıyla listeler | Yalnız okuma |
| `list_api_keys` | Bir takımın API anahtarlarını listeler, anahtar değerlerini göstermez | Yalnız okuma |
| `list_models` | Modelleri fiyat ve sınırlarıyla listeler | Yalnız okuma |
| `get_usage_summary` | Bu ayın bütçesini ve harcamasını gösterir | Yalnız okuma |
| `get_usage_history` | Günlük harcama, token ve istek sayılarını gösterir | Yalnız okuma |
| `create_api_key` | API anahtarı oluşturur ve bilgisayarınızda bir dosyaya kaydeder | Okuma ve API anahtarlarını değiştirme |
| `update_api_key` | Anahtarın bütçesini, modellerini veya süresini değiştirir | Okuma ve API anahtarlarını değiştirme |
| `delete_api_key` | Anahtarı kalıcı olarak siler | Okuma ve API anahtarlarını değiştirme |

## Ayarlar

| Değişken | Varsayılan değer |
|---|---|
| `GLASSHOUSE_PANEL_TOKEN` | Yok, girilmesi zorunludur |
| `GLASSHOUSE_PANEL_URL` | `https://panel.glasshouse.com.tr` |
| `GLASSHOUSE_KEY_DIR` | `~/.glasshouse/keys` |

## Güvenlik

- Belirtecinizi bir şifre gibi saklayın. Başkasının eline geçerse Profil sayfanızdan iptal edin.
- Yeni API anahtarı, yalnızca sizin okuyabileceğiniz bir dosyaya kaydedilir. Ajana anahtarın kendisi değil, dosyanın yolu iletilir.
- Belirteç yalnızca yukarıdaki araçların ihtiyaç duyduğu işlemlere izin verir. Ödemelere, kullanıcılara ve şirket ayarlarına erişemez.

## Lisans

[MIT](LICENSE)
