# How to use your Brain

Your company keeps its knowledge in **bundles**: one for prices, say, one for how jobs are done. Each bundle is a private folder on GitHub. You work with it by talking to Claude.

## Once, before you start

1. **Make a GitHub account** at [github.com](https://github.com/signup), if you don't have one. Give your admin your username.
2. **Accept the invitation** GitHub emails you. Until you do, you can't open any bundle.
3. **Keep your email private.** Go to [github.com/settings/emails](https://github.com/settings/emails) and tick **Keep my email addresses private**. Every change you make shows your name and email to everyone who can read that bundle.
4. **Get the Brain in Claude.** Your admin helps you add the 10x Brain plugin and the GitHub connector to your Claude app, and switch off the GitHub tools nobody needs.
5. **Check Claude is you on GitHub.** In a new chat, ask: "Use the GitHub connector to tell me which GitHub username you are signed in as." If it isn't yours, tell your admin.

## Every day

Start a new chat, and name the bundle in your first message, for example `kestrel-cycles/brain-prices-and-terms`.

| You want to | Type | Then |
|---|---|---|
| Ask a question | `/query` | Ask in plain words. Claude answers from the bundle and links the pages it used. If the bundle doesn't know, it says so. |
| Add something new: notes, an email, a transcript, a document | `/sync` | Paste it or attach it. Claude shows you which pages it will change, and asks. |
| Keep something you just decided or learned in the chat | `/save` | Claude shows you what it will write, and asks. |
| Check a bundle you own is still right | `/health-check` | Claude lists what's out of date or broken, and offers to fix the simple things. |

Pick these from the **/** menu in Claude. They may show as `10x-brain:query` and so on.

## Good to know

- **Claude always asks before it changes a bundle.** Read what it shows you. Say no if it's wrong.
- **If the new source disagrees with a page,** Claude asks which is right. Choose, or say you don't know and keep both.
- **Nobody approves your changes.** Your change goes in straight away. So check what Claude shows you before you say yes.
- **To undo a change,** ask Claude to undo it. If someone has changed the same page since, Claude stops and tells you.
- **PDFs and other files** aren't kept in the bundle. Claude keeps the text and a link to where the file lives.
- **"I can't open this bundle"** means one of three things: it doesn't exist, you aren't allowed to read it, or your admin hasn't added it to the connector yet. Ask your admin.
- **What you share with Claude goes to Anthropic**, the company that runs Claude. Use the Claude account your company chose, and don't paste passwords.
- **Don't use GitHub's website to change a bundle** unless your admin asks you to. Claude keeps the pages in order. Edits by hand can break that.
