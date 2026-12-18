> ## This plugin is replaced by 10xVault
>
> 10x Brain is no longer updated. **10xVault** keeps the same idea (sources kept as they arrived, readable pages built from them, health checks, undo) as a vault on your own computer.
>
> To bring a bundle across:
> 1. Clone the bundle's repository to your computer.
> 2. Install 10xVault:
>    ```
>    /plugin marketplace add Parallel79/10x-vault
>    /plugin install 10x-vault@parallel79
>    ```
>    If you also use AI Chief of Staff, you already have the `parallel79` marketplace: run `/plugin marketplace update parallel79` instead of the `add` line.
> 3. Open the cloned folder in Claude and run `/health-check`. It shows what will change and asks first. The bundle on GitHub isn't touched.
>
> Then uninstall 10x Brain (`/plugin uninstall 10x-brain@10x-brain`) so the commands don't clash. This repository will be archived.

---

# 10x Brain

Your company's knowledge, kept true, in one place your team can ask.

The Brain keeps each part of your company's knowledge in its own private folder on GitHub. We call each part a **bundle**. GitHub decides who can open each bundle. Your team adds to it and asks it questions by talking to Claude.

This page is for the **Brain admin**: the one person who sets the Brain up. You don't need to know how to code. You will copy a few lines into the Terminal app, and Claude does the rest.

## What you need

- A Mac. (Windows hasn't been tried yet.)
- A paid Claude plan: Pro, Max, Team or Enterprise.
- About 45 minutes for this page.
- The notes from your Brain workshop, if you had one.

For the next step, `/setup`, you will also need a GitHub account and a GitHub organization. A free organization is enough. You don't need them yet.

## Step 1. Open the Terminal

Press **Cmd + Space**, type **Terminal**, and press **Return**. A window opens where you can type.

In this guide, a grey box is something to type or paste into the Terminal. Paste it, then press **Return**. Copy one box at a time.

## Step 2. Install git

Paste:

```
git --version
```

- If it prints a version number, such as `git version 2.50.1`, you're done.
- If a window asks to install the "command line developer tools", click **Install**, wait until it finishes, then paste the line again.

## Step 3. Install Python

Your Mac may already have Python, but it is usually too old.

1. Go to [python.org/downloads](https://www.python.org/downloads/) and click the yellow **Download Python** button.
2. Open the file you downloaded and click through the installer.
3. **Close the Terminal window and open a new one.**
4. Paste:

   ```
   python3 --version
   ```

   It should say `Python 3.10` or higher, for example `Python 3.13.1`. If it says `3.9`, close the Terminal, open a new one and try again.

5. Paste this to add the one extra piece the Brain needs:

   ```
   python3 -m pip install pyyaml
   ```

6. Check it worked. This should print nothing at all:

   ```
   python3 -c "import yaml"
   ```

## Step 4. Install Claude Code

Claude Code is Claude in the Terminal. Paste:

```
curl -fsSL https://claude.ai/install.sh | bash
```

When it finishes, close the Terminal window and open a new one. Then paste:

```
claude --version
```

It should print a version number.

## Step 5. Install the Brain

Paste these two lines, one at a time:

```
claude plugin marketplace add Parallel79/10x-brain
```

```
claude plugin install 10x-brain@10x-brain
```

The second one should say the plugin was installed.

## Step 6. Make a folder for your Brain's files

Your Brain's list of bundles lives in this folder on your Mac. Paste:

```
mkdir -p ~/Documents/Brain && cd ~/Documents/Brain
```

Then start Claude:

```
claude
```

The first time, Claude asks you to sign in to your Claude account in the browser. Do that, then come back to the Terminal. If it asks whether you trust this folder, say yes.

## Step 7. Run `/intake`

In Claude, type:

```
/10x-brain:intake
```

and press **Return**. Then tell Claude, in your own words, who you are and what your company does.

Claude asks you one question at a time: where your knowledge is today, how it groups into bundles, and, for each bundle, who may read it, who owns it and who may change it. Answer in plain words. Say "I don't know" when you don't. Claude picks the safe choice and you can change it later.

At the end, Claude shows you a summary table. Check every name and every bundle. When it's right, say yes. Claude saves it as `brain-manifest.md` in your Brain folder.

`/intake` doesn't create anything on GitHub. Nothing changes until you run `/setup` and say yes to its plan.

**To stop and come back later:** type `/exit`. Next time, open the Terminal, paste `cd ~/Documents/Brain && claude`, and run `/10x-brain:intake` again. If Claude had already saved a draft, it picks up from there. If not, it starts again.

## Next

- **Set up GitHub and your bundles:** [Admin guide](docs/guides/admin.md)
- **For your team:** [How to use your Brain](docs/guides/staff.md)

## If something goes wrong

- **`command not found: claude`:** close the Terminal, open a new one, and try again.
- **`command not found: python3`, or the version is 3.9:** do Step 3 again, then open a new Terminal window.
- **`No module named yaml`:** paste `python3 -m pip install pyyaml` again.
- **`/10x-brain:intake` isn't recognised:** type `/exit`, paste `claude plugin install 10x-brain@10x-brain` and start Claude again.

## About

The 10x Brain is by Parallel79°. It is open source under the MIT licence. Building or changing the plugin itself: [docs/BUILDING.md](docs/BUILDING.md).
