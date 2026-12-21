# ChatGPT sign-in feasibility on macOS

Run `python3 sweet_pea/chatgpt/probe.py` from the checkout with the Codex CLI on PATH.
This offline check generates protocol schemas in a temporary home. It starts no
server, opens no browser and sends no scene data. A pass confirms the CLI advertises
the expected messages. Sign-in, image generation and scene editing remain untested.

## Next test

Use a dedicated Codex home for an opt-in Mac prototype. Follow the
[App Server protocol](https://learn.chatgpt.com/docs/app-server) to initialize,
read account status, start ChatGPT login in the system browser, match the login
completion ID and recheck the account. Test cancellation and logout without
disturbing other [Codex sessions](https://developers.openai.com/codex/auth/).
Keep credentials out of Blender files. Stock Blender must work if Codex is absent.

For iPadOS and visionOS, verify a supported client and sign-in flow separately
on each device. Require a signed-out start through a first assistant reply with
the Mac off. The Mac CLI probe cannot establish either platform's support.
