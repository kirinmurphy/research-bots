# Setup

You find each person's settings, and help them create the settings when they are missing. Settings are personal, so they live outside this repository: one copy of the repository, or several worktrees of it, all read the same settings.

## Where settings live

All settings are in one file, `~/.config/research-bots/settings.yml`, shaped like `setup/settings.example.yml`.

| Setting | Key in the file |
| --- | --- |
| Storage folder | `storage_folder` |

## Read the settings

1. Read `~/.config/research-bots/settings.yml` and use its `storage_folder` value.
2. Expand a leading `~` to the home folder. Check that the folder exists.
3. If no path was found, or the folder does not exist, stop and run **Create the settings** below. Do not pick a folder yourself.

## Find the subject folder

A subject is one research domain. Each has its own folder in the storage folder, holding its stored sources, its findings and a subject file, `subject.md`, that says what the subject covers. Every stage starts from that folder and writes only inside it, with one exception: the review page, `viewer.html`, sits at the top of the storage folder because it shows every subject.

1. The subject is `programming`. Choosing or adding another is not built yet: if the owner names another subject, say so and stop, and leave out any line the stage ends its reports with.
2. Find the storage folder as **Read the settings** says. Call it `<storage>`.
3. The subject folder is `<storage>/programming/`. Create it if it does not exist.
4. If its `subject.md` exists, use it as it is and ask nothing; only ranking may ask for a project that is missing from it. If not, show the owner a copy of `setup/subject.example.md` with the subject's name filled in, and ask them to fill in every section. You may suggest wording from what they have told you, but write nothing they have not agreed to. Once they agree, write `subject.md` without the template's guidance in angle brackets, then go on with the action they asked for.

## Create the settings

Ask the owner one question at a time, and write nothing until they answer.

1. **Storage folder.** Ask where sources and findings should be stored. It must be outside this repository. Any folder works: a Git repository, a Google Drive or Dropbox folder synced to this computer, or a plain local folder; suggest one with a backup or history if the content matters.
2. Show the owner the file you will write, based on `setup/settings.example.yml`, and write it to `~/.config/research-bots/settings.yml` once they agree. Create the folder they named if it does not exist and they agree.
3. If the storage folder is a Git repository, add `viewer.html` and `.viewer.html.*.partial` to its `.gitignore`. Intake builds that page from the stored sources, so keeping it in history would save everything twice; the second line covers the file a build writes the page to first, which an interrupted build can leave behind.
4. Go back to the action that needed the settings.
