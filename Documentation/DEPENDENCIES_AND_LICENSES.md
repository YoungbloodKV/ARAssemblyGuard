# Dependencies, assets and declarations

Application runtime: Python 3.10+, FastAPI, Uvicorn, HTTPX, OpenAI Python client and Google GenAI client, with exact locally installed versions in `requirements.txt`. Transitive dependencies are installed by pip. Frontend source uses React/TypeScript/Vite; package-lock.json records its dependency tree. Node is needed only for rebuilding. The prebuilt frontend is included. Contact-sheet authoring used the already installed Pillow in the developer tools Python; Pillow is not required to run the studio.

Unreal generation uses a separately licensed Unreal Engine 5.6.1 installation, its Python Editor Script Plugin and Editor Scripting Utilities, plus project-generated geometry/materials. Engine binaries, Engine BasicShapes and engine fonts are not redistributed. The factory asset list is extracted from the actual editor Asset Registry. Earlier imported external models are preserved in the developer workspace but are outside this bounded factory dependency closure and are not bundled. The package makes no independent licence grant for Epic assets or third-party assets.

No homepage photograph was supplied or downloaded. The interface uses an original CSS gradient fallback and genuine Unreal preview images. No third-party photo source/licence is claimed.

Development assistance: OpenAI Codex coding assistant, Unreal Python scripting, local shell tools and browser/computer-use verification. Historical assistant model identities were not all retained; do not invent them. Evaluated models: GPT-5.4 mini (six genuine records) and Gemini 3.8 Flash (one genuine record). Other model variants are not claimed live-verified. No AI-generated/edited bitmap replaces any benchmark evidence.

The user controls licensing of their original source and generated project content. The user reports organizer approval of CPU-only hosting with a separate reproducible Unreal source pipeline. Third-party attribution and the ten-task exclusion are documented in THIRD_PARTY_NOTICES.md. This package is prepared for the requested review, not automatically uploaded or submitted.
