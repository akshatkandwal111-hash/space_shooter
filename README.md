# Space Shooter

A small space shooting game built with Streamlit and JavaScript, with an optional AI-generated boss using the Gemini API.

## Features
- Move your ship and fire through a starry space background
- Yellow ships fly past, red ships shoot at you
- A triangle boss with 4 guns appears after 20 red ships are destroyed
- Fireworks when you win, a ship explosion when you lose
- Optional: Gemini creates a new boss name and taunt

## Controls
| Action | Keyboard | Controller |
|---|---|---|
| Move | W A S D | Left stick or D-pad |
| Fire | Space | A |
| Start | Click the game | Start |
| Play again | R | Start |

## Points and lives
- Yellow ship: 10 points
- Red ship: 20 points (takes 2 hits)
- Boss: 500 points (150 HP)
- You have 5 lives

## How to run
You need Python installed.

```
pip install -U -r requirements.txt
streamlit run space_game.py
```

On Windows, if `pip` is not found, use `py -m pip` and `py -m streamlit`.

Click the black game area before using the keys.

## Gemini API (optional)
The game works without it. To create a new boss, paste your own API key in the sidebar and click **Create a new boss with AI**. Never put your key in the code or upload it to GitHub.

## Built with
Python, Streamlit, JavaScript (HTML canvas), Gemini API. Made with AI-assisted coding.
