"""Audio menu used when a person is detected.

Shared command handling lives in ``mafil_voice`` so this file and
``docker/voiceMenu.py`` stay in sync.
"""

from mafil_voice import main


if __name__ == "__main__":
    raise SystemExit(main())
