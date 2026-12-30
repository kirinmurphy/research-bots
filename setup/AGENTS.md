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

1. Find the storage folder as **Read the settings** says. Call it `<storage>`.
2. Find the subjects: the folders directly inside `<storage>` that hold a `subject.md` or a `01-intake/` folder.
3. Choose the subject by the first row that fits:

   | Situation | Subject |
   | --- | --- |
   | The request or prompt names a subject | That one. When it is not on the list, do not take a near match without asking: show the owner the list, and ask whether they mean one of those or want to add it |
   | What the request names, such as a source id or a recommendation, is stored in exactly one of them | That one |
   | This conversation is already working in one | The same one, until the owner names another |
   | There is one subject | That one |
   | There are none | Follow **Add a subject** below, then go on |
   | Anything else | Ask the owner which one, and give the list |

   A fresh reader never asks or adds a subject: when its prompt names none that is on the list, it says so and stops.
4. The subject folder is `<storage>/<subject>/`. If its `subject.md` exists, use it as it is and ask nothing; only ranking may ask for a project that is missing from it. If not, write it as steps 2 and 3 of **Add a subject** say.
5. When there are several subjects, name the one you used in the report.

A request for several subjects, such as taking one source in for two of them, is done for each in turn. Each keeps its own copy and its own findings, because what a subject covers decides which claims are taken.

## List the subjects

When the owner only asks which subjects there are, do steps 1 and 2 of **Find the subject folder**, give them the names, or say that there are none yet, and stop. Choose none and add none.

## Add a subject

Follow this when the owner asks for a new subject. It changes nothing in this repository. Find the storage folder first, as **Read the settings** says, and call it `<storage>`.

1. Agree on a name: lower case with hyphens, such as `home-energy`, and not the name of anything already in `<storage>`.
2. Show the owner a copy of `setup/subject.example.md` with the subject's name filled in, and ask them to fill in every section. You may suggest wording from what they have told you, but write nothing they have not agreed to.
3. Once they agree, create `<storage>/<subject>/` if it does not exist, and write `subject.md` there without the template's guidance in angle brackets.
4. Go on with the action they asked for. If they asked only for the subject, say that it is ready to take in sources. A source stored under another subject is not shared: to use it here, take it in again for this one.

## Create the settings

Ask the owner one question at a time, and write nothing until they answer.

1. **Storage folder.** Ask where sources and findings should be stored. It must be outside this repository. Any folder works: a Git repository, a Google Drive or Dropbox folder synced to this computer, or a plain local folder; suggest one with a backup or history if the content matters.
2. Show the owner the file you will write, based on `setup/settings.example.yml`, and write it to `~/.config/research-bots/settings.yml` once they agree. Create the folder they named if it does not exist and they agree.
3. If the storage folder is a Git repository, add `viewer.html` and `.viewer.html.*.partial` to its `.gitignore`. Intake builds that page from the stored sources, so keeping it in history would save everything twice; the second line covers the file a build writes the page to first, which an interrupted build can leave behind.
4. Go back to the action that needed the settings.
