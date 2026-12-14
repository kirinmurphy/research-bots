# Setup

You find each person's settings, and help them create the settings when they are missing. Settings are personal, so they live outside this repository: one copy of the repository, or several worktrees of it, all read the same settings.

## Where settings live

| Setting | Where it is read from, first match wins |
| --- | --- |
| Storage folder | 1. The `RESEARCH_BOTS_STORAGE` environment variable<br>2. The `Storage folder:` line in `~/.config/research-bots/settings.md` |

The settings file has the shape of `setup/settings.example.md`. The environment variable is for a one-off override, such as a test folder; agent apps do not always see variables set in a shell profile, so the file is the normal place.

## Read the settings

1. Run `printenv RESEARCH_BOTS_STORAGE`. If it prints a path, use it.
2. Otherwise read `~/.config/research-bots/settings.md` and use its `Storage folder:` line.
3. Expand a leading `~` to the home folder. Check that the folder exists.
4. If no path was found, or the folder does not exist, stop and run **Create the settings** below. Do not pick a folder yourself.

## Create the settings

Ask the owner one question at a time, and write nothing until they answer.

1. **Storage folder.** Ask where sources and findings should be stored. It must be outside this repository. Any folder works: a Git repository, a Google Drive or Dropbox folder synced to this computer, or a plain local folder; suggest one with a backup or history if the content matters.
2. Show the owner the file you will write, based on `setup/settings.example.md`, and write it to `~/.config/research-bots/settings.md` once they agree. Create the folder they named if it does not exist and they agree.
3. Go back to the action that needed the settings.
