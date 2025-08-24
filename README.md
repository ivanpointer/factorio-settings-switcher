# Factorio Settings Switcher

A Python script that allows you to quickly switch between different Factorio configurations before launching the game. Perfect for users who play on different setups (desk vs. laptop) or want to quickly toggle between fullscreen and windowed mode.

## 🚀 Features

- **Keybind Profile Switching**: Swap between different keyboard layouts/setups instantly
- **Screen Mode Control**: Toggle between fullscreen, windowed, and borderless modes
- **Cross-Platform**: Works on Windows, macOS, and Linux
- **Automatic Backups**: Creates timestamped backups before every change
- **Backup Management**: List, restore, and auto-cleanup old backups
- **Dry-Run Mode**: Preview changes without applying them
- **Safe Operations**: Always creates backups and handles errors gracefully

## 📋 Requirements

- Python 3.6 or higher
- Factorio installed with accessible config directory

## 🛠️ Installation

1. Download `factorio_config.py` to any convenient location
2. Make sure Python 3.6+ is installed on your system
3. That's it! No additional dependencies required.

## 📁 Setup

### 1. Locate Your Factorio Config Directory

The script automatically finds your Factorio config directory:
- **Windows**: `%APPDATA%\Factorio\config\`
- **macOS**: `~/Library/Application Support/factorio/config/`
- **Linux**: `~/.factorio/config/`

### 2. Create Keybind Profile Files

Create separate `.ini` files for each keyboard setup in your config directory:

```
Factorio/config/
├── config.ini                    # Main Factorio config (auto-managed)
├── keybinds-desk.ini             # Your desk setup keybinds
├── keybinds-portable.ini         # Your laptop keybinds
└── keybinds-gaming.ini           # Your gaming keypad setup (optional)
```

### 3. Keybind Profile Format

Each keybind file should contain only the `[controls]` section:

```ini
[controls]
move-up=keyboard:W
move-down=keyboard:S
move-left=keyboard:A
move-right=keyboard:D
rotate=keyboard:R
mine=mouse-button:1
build=mouse-button:2
open-character-gui=keyboard:E
open-technology-gui=keyboard:T
# ... add all your keybinds here
```

**💡 Tip**: You can export your current keybinds by copying the `[controls]` section from your main `config.ini` file.

## 🎮 Usage

### Basic Commands

```bash
# Switch to 'desk' profile and fullscreen mode
python factorio_config.py --profile desk --screen fullscreen

# Switch only keybind profile
python factorio_config.py --profile portable

# Switch only screen mode
python factorio_config.py --screen windowed

# Use short arguments
python factorio_config.py -p desk -s fullscreen
```

### Backup Management

```bash
# List all available backups
python factorio_config.py --list-backups

# Restore from the most recent backup
python factorio_config.py --restore

# Restore from a specific backup
python factorio_config.py --restore 20241224_143052

# Keep more backup files (default: 10)
python factorio_config.py --profile desk --keep-backups 20
```

### Preview Mode

```bash
# See what would change without applying it
python factorio_config.py --profile desk --screen fullscreen --dry-run

# Preview restore operation
python factorio_config.py --restore --dry-run
```

### Advanced Usage

```bash
# Use custom config directory
python factorio_config.py --profile desk --config-dir "/path/to/factorio/config"

# Get help
python factorio_config.py --help
```

## 📖 Command Reference

| Argument | Short | Description |
|----------|-------|-------------|
| `--profile PROFILE` | `-p` | Keybind profile name (e.g., 'desk', 'portable') |
| `--screen MODE` | `-s` | Screen mode: 'fullscreen', 'windowed', 'borderless' |
| `--config-dir PATH` | `-c` | Custom Factorio config directory |
| `--dry-run` | `-d` | Preview changes without applying them |
| `--list-backups` | | List all available backup files |
| `--restore [BACKUP]` | | Restore from backup (most recent if unspecified) |
| `--keep-backups N` | | Number of backup files to retain (default: 10) |
| `--help` | `-h` | Show help message |

## 🔒 Backup System

### Automatic Backups
- A timestamped backup is created before **every** configuration change
- Backup format: `config.ini.backup.YYYYMMDD_HHMMSS`
- Example: `config.ini.backup.20241224_143052`

### Backup Management
- **Auto-cleanup**: Old backups are automatically removed, keeping only the most recent ones
- **Safe restore**: When restoring, your current config is backed up first
- **Error recovery**: If something goes wrong, you'll know where your backup is

### Example Backup Timeline
```
config.ini.backup.20241224_143052  ← Most recent (after switching to desk setup)
config.ini.backup.20241224_142030  ← Before switching to windowed mode  
config.ini.backup.20241224_141015  ← Before switching to portable setup
config.ini.backup.20241223_095412  ← Yesterday's changes
...
```

## 🚨 Troubleshooting

### Common Issues

**"Config file not found"**
- Make sure Factorio has been run at least once to generate the config file
- Check if you're using a custom Factorio installation path

**"Keybind profile 'X' not found"**
- Ensure your profile file exists: `keybinds-X.ini`
- Check the filename spelling and case sensitivity

**"Permission denied" when saving**
- Make sure Factorio is not running when you use the script
- Check file permissions in your Factorio config directory

### Recovery

**If your config gets corrupted:**
```bash
# List available backups
python factorio_config.py --list-backups

# Restore from most recent backup
python factorio_config.py --restore

# Or restore from a specific backup
python factorio_config.py --restore 20241224_143052
```

**If you want to start fresh:**
1. Rename your current `config.ini` to `config.ini.old`
2. Launch Factorio to generate a new default config
3. Set up your keybinds in-game
4. Use the script to create your profile files

## 💡 Tips & Best Practices

### Setting Up Profiles
1. **Start with your main setup**: Configure Factorio with your primary keyboard/setup
2. **Export the controls**: Copy the `[controls]` section to your first profile file
3. **Create variations**: Make copies and modify for different setups
4. **Test thoroughly**: Use `--dry-run` to preview changes before applying

### Workflow Examples

**Daily laptop/desktop switching:**
```bash
# Going to work (laptop setup)
python factorio_config.py -p portable -s windowed

# Back home (desktop setup)  
python factorio_config.py -p desk -s fullscreen
```

**Quick screen mode toggle:**
```bash
# Need to check something while Factorio is running
python factorio_config.py -s windowed

# Back to gaming
python factorio_config.py -s fullscreen
```

### Automation Ideas
- Create desktop shortcuts or batch files for common combinations
- Add to your shell aliases: `alias factorio-desk='python /path/to/factorio_config.py -p desk -s fullscreen'`
- Integrate with keyboard macro software for one-button switching

## 🤝 Contributing

Found a bug or have a feature request? This script is designed to be simple and reliable. Consider these areas for enhancement:

- Additional config sections (graphics settings, sound, etc.)
- Configuration templates/presets
- Integration with Factorio mod settings
- GUI version of the tool

## 📝 License

This script is provided as-is for personal use. Feel free to modify and distribute as needed.

## 🔄 Version History

- **v1.0**: Initial release with keybind and screen mode switching
- **v1.1**: Added comprehensive backup system with restore functionality
- **v1.2**: Added automatic backup cleanup and dry-run support for all operations

---

**Happy Engineering!** 🏭⚙️