# pip install playwright
# playwright install chromium

from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

# =========================
# CONFIGURAÇÕES
# =========================
LOGIN_URL = "https://www.mercadolivre.com.br/"
SUCCESS_URL = "https://www.mercadolivre.com.br/afiliados/hub?is_affiliate=true#menu-user"

STATE_DIR = Path("storage")
STATE_PATH = STATE_DIR / "default_state_ml.json"

SCREENSHOT_DIR = Path("screenshots")
SCREENSHOT_PATH = SCREENSHOT_DIR / "default_auth_success_ml.png"

HEADLESS = False
SLOW_MO = 150
LOGIN_TIMEOUT_MS = 300_000  # 5 minutos


def main():
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=HEADLESS,
            slow_mo=SLOW_MO,
        )

        context = browser.new_context()
        page = context.new_page()

        try:
            print(f"[INFO] Abrindo rota de login: {LOGIN_URL}")
            page.goto(LOGIN_URL, wait_until="domcontentloaded")

            print("[INFO] Faça o login manualmente no navegador aberto.")
            print(f"[INFO] Aguardando confirmação na rota: {SUCCESS_URL}")

            page.wait_for_url(f"{SUCCESS_URL}*", timeout=LOGIN_TIMEOUT_MS)
            page.wait_for_load_state("networkidle")

            context.storage_state(
                path=str(STATE_PATH),
                indexed_db=True,
            )

            page.screenshot(path=str(SCREENSHOT_PATH), full_page=True)

            print("[OK] Login confirmado com sucesso.")
            print(f"[OK] URL atual: {page.url}")
            print(f"[OK] Sessão salva em: {STATE_PATH.resolve()}")
            print(f"[OK] Screenshot salva em: {SCREENSHOT_PATH.resolve()}")

        except PlaywrightTimeoutError:
            print("[ERRO] Tempo esgotado aguardando a rota de confirmação.")
            print("[DICA] Verifique se o login foi concluído corretamente.")
        except Exception as e:
            print(f"[ERRO] Falha durante o processo: {e}")
        finally:
            browser.close()


if __name__ == "__main__":
    main()
