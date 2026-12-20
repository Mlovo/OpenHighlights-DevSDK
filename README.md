# OpenHighlights: The Open Event Bus for Gamers & Clip Creators 🎮

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%7C%2011-brightgreen.svg)]()
[![Hardware](https://img.shields.io/badge/GPU-AMD%20%7C%20Intel-orange.svg)]()
[![AntiCheat](https://img.shields.io/badge/Anti--Cheat-Safe%20(No%20Injections)-success.svg)]()

[ 🇷🇺 Перейти к русской версии ](#-openhighlights-открытая-шина-событий-для-игроков-и-создателей-клипперов) | [ 🇬🇧 Read in English ](#-openhighlights-the-open-event-bus-for-gamers--clip-creators-1)

---

## 🇬🇧 OpenHighlights: The Open Event Bus for Gamers & Clip Creators

> **Intercept in-game kills, downeds, and highlights from supported games on AMD Radeon & Intel Arc GPUs without GeForce Experience!**  
> Build your own auto-clippers, OBS triggers, Discord bots, and audio alerts in just a few lines of code.

> [!WARNING]
> **Notice for NVIDIA GPU Users:**  
> Testing was conducted primarily on AMD GPUs; testing on NVIDIA graphics cards **has not been performed**. On systems with NVIDIA, the official ShadowPlay / GeForce Experience service (`nvcontainer.exe`) may already occupy the system named pipe. To run OpenHighlights on an NVIDIA GPU, you will most likely need to completely disable the official ShadowPlay and GeForce Experience background services. This project is primarily designed for **AMD Radeon** and **Intel Arc** users where in-game Highlights are otherwise locked out.

---

### 💡 Why do players need this?

Popular games already have **NVIDIA Highlights** code built-in. The game engine itself knows the exact millisecond you kill an enemy or get downed.

Normally, these events are only accessible to NVIDIA card owners through GeForce Experience with mandatory account login. For players on **AMD Radeon** or **Intel Arc**, this feature is disabled by default in game menus.

**OpenHighlights solves this:**
* 🔓 **Built for Non-NVIDIA GPUs:** Designed for AMD Radeon and Intel Arc graphics cards.
* ⚡ **Unlocks In-Game Highlights:** Enables the official in-game Highlights capture settings.
* 🛡️ **Safe for Anti-Cheat Systems:** No DLL injections or game memory tampering. The game normally sends events to the local Windows named pipe via its standard API (compatible with BattlEye, Easy Anti-Cheat, and other anti-cheat engines).
* ⌨️ **Direct Event-Driven Capture (No Key Simulation):** No emulated keyboard hotkeys, eliminating key collisions and gameplay interference. Your scripts receive pure events directly from the game.
* 🚀 **Build custom tools in 5 lines of code!**

---

### ⚡ Quickstart (1 Minute)

#### 1. One-time Setup
Right-click `install_shim.bat` and select **"Run as administrator"**.  
*(This copies the signed NVIDIA transport DLL to `C:\NvidiaShim` and registers it in the Windows Registry so games route to our local server).*

#### 2. Launch the Listener
Run `run_emulator.bat` or launch one of the examples:
```bash
python examples\01_simple_listener.py
```

#### 3. Launch the Game!
Launch one of the supported games. The game will automatically connect to the server, and every kill event will appear live in the console!

*(To test without launching a game, run `test_client.bat` — it simulates a match session and a highlight event).*

---

### 🛠️ How to write your own clipper:

Using the included `openhighlights` library, you can catch highlight events and trigger **any action**:

```python
from openhighlights import HighlightsServer

server = HighlightsServer()

@server.on_highlight
def my_clip_recorder(event):
    print(f"FRAG! Game: {event.game_name}, Event: {event.highlight_id}")
    print(f"Combat window: from {event.start_delta_ms}ms to {event.end_delta_ms}ms")
    
    # Put your custom actions here:
    # 1. Save replay buffer in OBS via WebSocket
    # 2. Trigger FFmpeg to cut a clip
    # 3. Post notification to Discord
    # 4. Play a sound effect in headphones

server.start()
```

---

### 📂 Ready-to-use Examples in `examples/`

| File | Description |
|------|-------------|
| [01_simple_listener.py](examples/01_simple_listener.py) | **Live Frag Counter:** Prints match session events and kills directly to the console. |
| [02_trigger_custom_recorder.py](examples/02_trigger_custom_recorder.py) | **Custom Recorder Hook:** Template to launch any external recording software or log combat timecodes for Premiere Pro / DaVinci Resolve. |
| [03_obs_websocket_trigger.py](examples/03_obs_websocket_trigger.py) | **OBS Studio Auto-Clipper:** Saves the OBS Replay Buffer over WebSocket without pressing keyboard hotkeys. |
| [04_discord_kill_feed.py](examples/04_discord_kill_feed.py) | **Discord Kill-Feed:** Posts your frags and victories to a Discord channel via Webhook. |
| [05_sound_notifier.py](examples/05_sound_notifier.py) | **Audio Alert:** Plays victory audio feedback in your headphones on every kill. |
| [06_csharp_app/](examples/06_csharp_app/) | **C# (.NET 8) Starter:** Template for developers building a modern Windows GUI application (WPF / WinUI 3). |

---

### 🎮 Supported & Verified Games

Tested and verified in real gameplay:
* **Hunt: Showdown 1896** (`HUNTER_KILLED`, `PLAYER_DOWNED`)
* **PUBG: BATTLEGROUNDS** (`KillOne`, `KillTwo`, `KillThreeMore`, `DBNOOther`, `DBNOSelf`, `Die`, `MatchFinish`)
* **War Thunder** (`kill`, `death`, `capture_zone`, `destroy_of_enemy_minibase`, `destroy_of_enemy_airfield`)
* **Kingdom Come: Deliverance** (54 story & combat event definitions)

> [!NOTE]
> Tested on AMD Radeon GPUs. If you test other games, please let us know!

---

### 🎬 Ready-made app: HuntReplay Studio
Want highlights without writing code? [HuntReplay Studio](https://github.com/Mlovo/HuntOpenHighlights) is a standalone clip recorder for Hunt: Showdown 1896 built on the same event bus: GPU encoding, automatic kill clips, a gallery and a built-in player in one portable EXE.

---

### 🤝 Feedback & Community

* **Tested another game?** If you test OpenHighlights with other games and confirm they work, please open an Issue or Pull Request to let us know! We would love to expand the verified games list together.
* **Building your own project?** If you use OpenHighlights in your own clipper, overlay, or bot, feel free to share it with the community — and a mention or attribution to this repository in your project is always greatly appreciated! ❤️

---

### 🧹 Complete Uninstallation

To restore your system to its original state:  
Right-click `uninstall_shim.bat` and select **"Run as administrator"**. The script will cleanly delete all registry keys and the `C:\NvidiaShim` directory.

---

### 📄 License
This project is open-source and distributed under the [MIT License](LICENSE). Feel free to build your clippers, fork, and share with the community!

---

<br>

---

## 🇷🇺 OpenHighlights: Открытая шина событий для игроков и создателей клипперов

> **Перехватывайте игровые фраги, ноки и хайлайты из поддерживаемых игр на видеокартах AMD Radeon и Intel Arc без GeForce Experience!**  
> Создавайте свои собственные авто-клипперы, триггеры для OBS, Discord-ботов и звуковые уведомления буквально в несколько строчек кода.

> [!WARNING]
> **Внимание для владельцев видеокарт NVIDIA:**  
> Работа на видеокартах NVIDIA **не тестировалась**. На системах с NVIDIA встроенная служба ShadowPlay / GeForce Experience (`nvcontainer.exe`) может удерживать системный пайп. Чтобы запустить OpenHighlights на NVIDIA, скорее всего потребуется полностью отключить официальный ShadowPlay и службы GeForce Experience. Проект в первую очередь ориентирован на пользователей **AMD Radeon** и **Intel Arc**, у которых функция хайлайтов заблокирована.

---

### 💡 Зачем это нужно игрокам?

В популярных играх уже вшит код **NVIDIA Highlights**. Сама игра знает, в какую миллисекунду вы убили противника или погибли. 

Обычно эти события доступны **только** владельцам карт NVIDIA через тяжелый GeForce Experience с обязательной регистрацией. Для игроков на **AMD Radeon** или **Intel Arc** эта функция заблокирована в меню игры.

**OpenHighlights решает эту проблему:**
* 🔓 **Создан для видеокарт не-NVIDIA:** Разработан для видеокарт AMD Radeon и Intel Arc.
* ⚡ **Разблокирует меню хайлайтов в играх:** В поддерживаемых играх становится активным официальный пункт записи лучших моментов.
* 🛡️ **Безопасно для античитов:** Никаких инжектов в память игры или подмены игровых файлов. Игра сама штатно отправляет события в локальный системный пайп Windows через стандартный интерфейс (работает с BattlEye, Easy Anti-Cheat и другими античитами).
* ⌨️ **Прямой захват событий без эмуляции клавиш:** Никаких хоткеев клавиатуры и залипаний клавиш. Скрипт получает чистое событие напрямую от игры.
* 🚀 **Пишите свои инструменты в 5 строк кода!**

---

### ⚡ Быстрый старт (За 1 минуту)

#### 1. Настройка системы (Один раз)
1. Нажмите правой кнопкой мыши по файлу `install_shim.bat` и выберите **«Запуск от имени администратора»**.
   *(Это скопирует официальную подписанную DLL от NVIDIA в `C:\NvidiaShim` и пропишет её в реестре Windows, чтобы игры видели шину хайлайтов).*

#### 2. Запуск готового слушателя
Запустите `run_emulator.bat` или запустите один из примеров:
```bash
python examples\01_simple_listener.py
```

#### 3. Запустите игру!
Запустите одну из поддерживаемых игр.  
Игра автоматически подключится к серверу, и при каждом фраге вы мгновенно увидите событие в консоли!

*(Для проверки без игры запустите `test_client.bat` — он сымитирует матч и фраг).*

---

### 🛠️ Как написать свой авто-клиппер?

С помощью встроенной библиотеки `openhighlights` вы можете поймать событие фрага и запустить **абсолютно любое действие**:

```python
from openhighlights import HighlightsServer

server = HighlightsServer()

@server.on_highlight
def my_clip_recorder(event):
    print(f"ФРАГ! Игра: {event.game_name}, Событие: {event.highlight_id}")
    print(f"Отрезок боя: от {event.start_delta_ms}мс до {event.end_delta_ms}мс")
    
    # Сюда вы можете вставить:
    # 1. Сохранение буфера в OBS через WebSocket
    # 2. Запуск FFmpeg для нарезки клипа
    # 3. Отправку сообщения в Discord
    # 4. Воспроизведение звука фрага в наушники

server.start()
```

---

### 📂 Готовые примеры в папке `examples/`

| Файл | Описание |
|------|----------|
| [01_simple_listener.py](examples/01_simple_listener.py) | **Живой счетчик фрагов:** Выводит события матча и фрагов прямо в консоль. |
| [02_trigger_custom_recorder.py](examples/02_trigger_custom_recorder.py) | **Хук своего рекордера:** Шаблон для запуска любой внешней программы записи или ведения лога таймкодов боя для Premiere/DaVinci. |
| [03_obs_websocket_trigger.py](examples/03_obs_websocket_trigger.py) | **Авто-клиппер для OBS Studio:** Сохраняет повтор в OBS по WebSocket без нажатия клавиш на клавиатуре! |
| [04_discord_kill_feed.py](examples/04_discord_kill_feed.py) | **Discord Kill-Feed:** Мгновенно шлет ваши фраги и победы в Discord-канал через Webhook. |
| [05_sound_notifier.py](examples/05_sound_notifier.py) | **Звуковой информатор:** Проигрывает победный звук в наушники при каждом фраге. |
| [06_csharp_app/](examples/06_csharp_app/) | **Шаблон на C# (.NET 8):** Для тех, кто хочет написать красивое GUI-приложение (WPF / WinUI 3). |

---

### 🎮 Подтверждённые и проверенные игры

Проверено в реальной работе на видеокарте AMD:
* **Hunt: Showdown 1896** (`HUNTER_KILLED`, `PLAYER_DOWNED`)
* **PUBG: BATTLEGROUNDS** (`KillOne`, `KillTwo`, `KillThreeMore`, `DBNOOther`, `DBNOSelf`, `Die`, `MatchFinish`)
* **War Thunder** (`kill`, `death`, `capture_zone`, `destroy_of_enemy_minibase`, `destroy_of_enemy_airfield`)
* **Kingdom Come: Deliverance** (54 сюжетных и боевых события)

> [!NOTE]
> Проверено на видеокартах AMD Radeon. Если вы проверите другие игры — напишите нам в Issues!

---

### 🎬 Готовое приложение: HuntReplay Studio
Нужны хайлайты без программирования? [HuntReplay Studio](https://github.com/Mlovo/HuntOpenHighlights) — автономный рекордер клипов для Hunt: Showdown 1896 на той же шине событий: запись на видеокарте, автоматические клипы с убийствами, галерея и встроенный плеер в одном портативном EXE.

---

### 🤝 Обратная связь и сообщество

* **Проверили в другой игре?** Буду очень рад, если вы протестируете OpenHighlights в других играх и напишете в Issues или создадите Pull Request с информацией, где ещё всё успешно завелось! Это поможет расширить список проверенных игр.
* **Используете в своих проектах?** Если вы создаёте свой клиппер, оверлей или бота на базе этого репозитория, делитесь своими наработками — и отдельное спасибо за упоминание или ссылку на этот репозиторий в ваших разработках! ❤️

---

### 🧹 Полное удаление из системы

Если захотите полностью вернуть систему в исходное состояние:  
Нажмите правой кнопкой мыши по `uninstall_shim.bat` и выберите **«Запуск от имени администратора»**. Скрипт начисто удалит все записи реестра и папку `C:\NvidiaShim`.

---

### 📄 Лицензия
Проект распространяется под открытой лицензией [MIT License](LICENSE). Делайте свои клипперы, форкайте и делитесь с комьюнити!
