#!/usr/bin/env python3
"""
Factorio Settings Switcher

This script allows you to switch keybind profiles and screen mode for Factorio
before launching the game.

Usage:
    python factorio_config.py --profile desk --screen fullscreen
    python factorio_config.py --profile portable
    python factorio_config.py --screen windowed
    python factorio_config.py -p desk -s fullscreen

Arguments:
    --profile, -p    Keybind profile name (e.g., 'desk', 'portable')
    --screen, -s     Screen mode: 'fullscreen', 'windowed', or 'borderless'
    --config-dir, -c Custom config directory path (optional)
    --dry-run, -d    Show what would be changed without making changes
    --help, -h       Show this help message
"""

import argparse
import configparser
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path


def get_factorio_config_dir():
    """Get the default Factorio config directory based on OS."""
    if sys.platform == "win32":
        return Path(os.environ.get('APPDATA', '')) / 'Factorio' / 'config'
    elif sys.platform == "darwin":  # macOS
        return Path.home() / 'Library' / 'Application Support' / 'factorio' / 'config'
    else:  # Linux and others
        return Path.home() / '.factorio' / 'config'


def create_backup(config_path, dry_run=False):
    """Create a timestamped backup of the config file."""
    if not config_path.exists():
        print("Warning: No existing config file to backup")
        return None

    # Generate timestamp for backup filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = config_path.parent / f"config.ini.backup.{timestamp}"

    if dry_run:
        print(f"Would create backup: {backup_path}")
        return backup_path

    try:
        shutil.copy2(config_path, backup_path)
        print(f"✓ Backup created: {backup_path}")
        return backup_path
    except Exception as e:
        print(f"Warning: Failed to create backup: {e}")
        return None


def cleanup_old_backups(config_dir, keep_count=10, dry_run=False):
    """Remove old backup files, keeping only the most recent ones."""
    backup_pattern = "config.ini.backup.*"
    backup_files = sorted(
        [f for f in config_dir.glob(backup_pattern) if f.is_file()],
        key=lambda x: x.stat().st_mtime,
        reverse=True
    )

    if len(backup_files) <= keep_count:
        return

    files_to_remove = backup_files[keep_count:]

    if dry_run:
        print(f"Would remove {len(files_to_remove)} old backup files:")
        for f in files_to_remove:
            print(f"  {f.name}")
        return

    for backup_file in files_to_remove:
        try:
            backup_file.unlink()
            print(f"Removed old backup: {backup_file.name}")
        except Exception as e:
            print(f"Warning: Failed to remove {backup_file.name}: {e}")


def list_backups(config_dir):
    """List available backup files."""
    backup_pattern = "config.ini.backup.*"
    backup_files = sorted(
        [f for f in config_dir.glob(backup_pattern) if f.is_file()],
        key=lambda x: x.stat().st_mtime,
        reverse=True
    )

    if not backup_files:
        print("No backup files found.")
        return

    print(f"Found {len(backup_files)} backup files:")
    for backup_file in backup_files:
        mtime = datetime.fromtimestamp(backup_file.stat().st_mtime)
        size = backup_file.stat().st_size
        print(f"  {backup_file.name} ({size} bytes, {mtime.strftime('%Y-%m-%d %H:%M:%S')})")


def restore_backup(config_dir, backup_name=None, dry_run=False):
    """Restore from a backup file."""
    config_path = config_dir / 'config.ini'

    if backup_name:
        # Restore specific backup
        if not backup_name.startswith('config.ini.backup.'):
            backup_name = f'config.ini.backup.{backup_name}'
        backup_path = config_dir / backup_name
    else:
        # Restore most recent backup
        backup_pattern = "config.ini.backup.*"
        backup_files = sorted(
            [f for f in config_dir.glob(backup_pattern) if f.is_file()],
            key=lambda x: x.stat().st_mtime,
            reverse=True
        )

        if not backup_files:
            print("No backup files found to restore from.")
            return False

        backup_path = backup_files[0]

    if not backup_path.exists():
        print(f"Error: Backup file not found: {backup_path}")
        return False

    if dry_run:
        print(f"Would restore config from: {backup_path}")
        return True

    try:
        # Create backup of current config before restoring
        if config_path.exists():
            current_backup = create_backup(config_path, dry_run=False)
            if current_backup:
                print(f"Current config backed up before restore")

        shutil.copy2(backup_path, config_path)
        print(f"✓ Configuration restored from: {backup_path.name}")
        return True
    except Exception as e:
        print(f"Error restoring backup: {e}")
        return False
    """Load the main Factorio config file."""
    config = configparser.ConfigParser()
    config.optionxform = str  # Preserve case sensitivity

    if not config_path.exists():
        print(f"Error: Config file not found at {config_path}")
        sys.exit(1)

    try:
        config.read(config_path, encoding='utf-8')
        return config
    except Exception as e:
        print(f"Error reading config file: {e}")
        sys.exit(1)


def load_keybind_profile(config_dir, profile_name):
    """Load a keybind profile from a snippet file."""
    keybind_file = config_dir / f'keybinds-{profile_name}.ini'

    if not keybind_file.exists():
        print(f"Error: Keybind profile '{profile_name}' not found at {keybind_file}")
        print(f"Expected file: keybinds-{profile_name}.ini")
        sys.exit(1)

    profile_config = configparser.ConfigParser()
    profile_config.optionxform = str  # Preserve case sensitivity

    try:
        profile_config.read(keybind_file, encoding='utf-8')
        return profile_config
    except Exception as e:
        print(f"Error reading keybind profile: {e}")
        sys.exit(1)


def apply_keybind_profile(main_config, profile_config, dry_run=False):
    """Apply keybind profile to the main config."""
    if 'controls' not in profile_config:
        print("Warning: No [controls] section found in keybind profile")
        return False

    if dry_run:
        print("Would apply keybind changes:")
        for key, value in profile_config['controls'].items():
            current = main_config.get('controls', key, fallback='<not set>')
            print(f"  {key}: {current} → {value}")
        return True

    # Ensure [controls] section exists in main config
    if 'controls' not in main_config:
        main_config.add_section('controls')

    # Replace all controls from the profile
    for key, value in profile_config['controls'].items():
        main_config.set('controls', key, value)

    print(f"Applied keybind profile with {len(profile_config['controls'])} bindings")
    return True


def apply_screen_mode(main_config, screen_mode, dry_run=False):
    """Apply screen mode setting to the main config."""
    # Ensure [graphics] section exists
    if 'graphics' not in main_config:
        main_config.add_section('graphics')

    # Map user-friendly names to config values
    screen_modes = {
        'fullscreen': 'true',
        'windowed': 'false',
        'borderless': 'borderless'  # Some versions support this
    }

    if screen_mode.lower() not in screen_modes:
        print(f"Error: Invalid screen mode '{screen_mode}'")
        print("Valid options: fullscreen, windowed, borderless")
        return False

    config_value = screen_modes[screen_mode.lower()]
    current_value = main_config.get('graphics', 'fullscreen', fallback='<not set>')

    if dry_run:
        print(f"Would change screen mode: {current_value} → {config_value}")
        return True

    main_config.set('graphics', 'fullscreen', config_value)
    print(f"Set screen mode to: {screen_mode}")
    return True


def save_config(config, config_path, dry_run=False):
    """Save the modified config back to file."""
    if dry_run:
        print(f"Would save changes to: {config_path}")
        return True

    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            config.write(f, space_around_delimiters=True)
        print(f"Configuration saved to: {config_path}")
        return True
    except Exception as e:
        print(f"Error saving config: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Switch Factorio keybind profiles and screen mode',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --profile desk --screen fullscreen
  %(prog)s --profile portable
  %(prog)s --screen windowed
  %(prog)s -p desk -s fullscreen --dry-run
  %(prog)s --list-backups
  %(prog)s --restore
  %(prog)s --restore 20241224_143052
        """
    )

    parser.add_argument(
        '--profile', '-p',
        help='Keybind profile name (looks for keybinds-PROFILE.ini)'
    )

    parser.add_argument(
        '--screen', '-s',
        choices=['fullscreen', 'windowed', 'borderless'],
        help='Screen mode to set'
    )

    parser.add_argument(
        '--config-dir', '-c',
        type=Path,
        help='Custom Factorio config directory path'
    )

    parser.add_argument(
        '--dry-run', '-d',
        action='store_true',
        help='Show what would be changed without making changes'
    )

    parser.add_argument(
        '--list-backups',
        action='store_true',
        help='List available backup files and exit'
    )

    parser.add_argument(
        '--restore',
        metavar='BACKUP',
        help='Restore from backup (specify backup timestamp or leave empty for most recent)'
    )

    parser.add_argument(
        '--keep-backups',
        type=int,
        default=10,
        help='Number of backup files to keep (default: 10)'
    )

    args = parser.parse_args()

    # Determine config directory
    config_dir = args.config_dir or get_factorio_config_dir()
    config_path = config_dir / 'config.ini'

    print(f"Using config directory: {config_dir}")

    # Handle special commands first
    if args.list_backups:
        list_backups(config_dir)
        return

    if args.restore is not None:
        if args.dry_run:
            print("=== DRY RUN MODE ===")
        restore_backup(config_dir, args.restore or None, args.dry_run)
        return

    # Check that at least one option is provided for normal operation
    if not args.profile and not args.screen:
        parser.error("Must specify at least --profile or --screen")

    if args.dry_run:
        print("=== DRY RUN MODE - No changes will be made ===")

    # Create backup before making changes (unless dry run)
    backup_created = None
    if not args.dry_run:
        backup_created = create_backup(config_path, args.dry_run)
    else:
        create_backup(config_path, args.dry_run)  # Show what would be backed up

    # Load main config
    main_config = load_config(config_path)

    changes_made = False

    # Apply keybind profile if specified
    if args.profile:
        profile_config = load_keybind_profile(config_dir, args.profile)
        if apply_keybind_profile(main_config, profile_config, args.dry_run):
            changes_made = True

    # Apply screen mode if specified
    if args.screen:
        if apply_screen_mode(main_config, args.screen, args.dry_run):
            changes_made = True

    # Save changes if any were made
    if changes_made and not args.dry_run:
        if save_config(main_config, config_path):
            print("✓ Configuration updated successfully!")
            # Clean up old backups
            cleanup_old_backups(config_dir, args.keep_backups, dry_run=False)
        else:
            # If save failed and we created a backup, inform user
            if backup_created:
                print(f"Config save failed, but backup is available at: {backup_created}")
            sys.exit(1)
    elif args.dry_run:
        print("=== End dry run ===")
    else:
        print("No changes were made.")


if __name__ == '__main__':
    main()