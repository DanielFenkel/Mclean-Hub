# Putting the McLean Packaging Industry Information Hub on GitHub

This takes about 15 minutes. Everything happens in your web browser, and nothing
needs to be installed. When you're done, the site lives at an address like
`https://YOUR-USERNAME.github.io/packaging-news/` and updates itself every morning.

A few words you'll see:
- **Repository ("repo")**: a project folder stored on GitHub.
- **Commit**: saving a change on GitHub. Every save has a short note.
- **GitHub Pages**: GitHub's free website hosting.
- **GitHub Actions**: GitHub's robot that runs the program for you on a schedule.

---

## Step 1. Make a GitHub account

1. Go to https://github.com/signup and create a free account.
2. Remember your **username**: it becomes part of the website address.

### Choosing names for a nicer web address (free)

Your site address is built from your GitHub username and the repository name:

| You choose | Site address |
|---|---|
| Username `mcleanpackaging`, repository `news` | `https://mcleanpackaging.github.io/news/` |
| Username `mcleanpackaging`, repository **`mcleanpackaging.github.io`** | `https://mcleanpackaging.github.io` (shortest free option) |

So pick a username you'd be happy to see in the address (you can make a separate
account just for this). If you name the repository exactly `USERNAME.github.io`,
the site sits right at `https://USERNAME.github.io` with nothing after it.

## Step 2. Create an empty repository

1. Signed in, click the **+** at the top right, then **New repository**.
2. **Repository name**: `packaging-news` (or anything you like, no spaces).
3. Choose **Public**. Free GitHub Pages sites need a public repository. Anyone could
   see the code and news list, but there's nothing private in it.
4. Leave all the "Add README / .gitignore / license" options **off**.
5. Click **Create repository**.

## Step 3. Upload the files

1. On the new repository's page, click the link **uploading an existing file**
   (or **Add file > Upload files**).
2. Open your project folder in Finder (Desktop > Claude Packaging Website).
3. Select and drag these into the browser window:
   - `config.py`
   - `packaging_news.py`
   - `requirements.txt`
   - `README.md`
   - `GITHUB_SETUP.md`
   - the `docs` folder
   - the `data` folder

   **Don't** upload `.venv` or `output`; they're only for your computer.
4. Wait until every file is listed, then scroll down and click **Commit changes**.

## Step 4. Add the daily automation file

Finder hides folders whose names start with a dot, so this one is easiest to create
directly on GitHub:

1. In your repository, click **Add file > Create new file**.
2. In the file name box, type exactly: `.github/workflows/daily-news.yml`
   (typing each `/` makes a folder; that's expected).
3. On your Mac, open the file `.github/workflows/daily-news.yml` from the project
   folder in TextEdit. In Finder, press **Cmd + Shift + .** (period) to show hidden
   folders. Copy everything (Cmd+A, Cmd+C).
4. Paste it into the big box on GitHub (Cmd+V).
5. Click **Commit changes...**, then **Commit changes** again.

## Step 5. Turn on GitHub Pages

1. In your repository, click **Settings** (top row, gear icon).
2. In the left menu, click **Pages**.
3. Under **Build and deployment > Source**, choose **GitHub Actions**.

## Step 6. Let the robot save its results

1. Still in **Settings**, in the left menu click **Actions > General**.
2. Scroll to **Workflow permissions**, choose **Read and write permissions**, and click **Save**.

## Step 7. Run it for the first time

1. Click the **Actions** tab at the top. If GitHub asks, click the button to enable workflows.
2. In the left list, click **Daily packaging news**.
3. Click **Run workflow** (on the right), then the green **Run workflow** button.
4. After a few seconds a run appears. Wait for a green check mark (about 2 minutes).
   A red X means something failed; click it to see what (and send me a screenshot).
5. Go back to **Settings > Pages**. At the top it shows **"Your site is live at ..."**.
   Open that link. That's the address to bookmark and send to your dad.

From now on it runs by itself every morning at about 7:00 AM New York time (GitHub
sometimes starts a few minutes late). You can always run it early with Step 7.

---

## Optional: your own domain (about $10 to $15 a year)

For an address like `mcleanpackaginghub.com` or `news.mcleanpackaging.com`:

1. Buy the domain from a registrar such as Cloudflare, Porkbun or Namecheap.
2. In your repository, go to **Settings > Pages > Custom domain**, type the domain, and click **Save**.
3. At the registrar, open the domain's **DNS settings** and add records:
   - For a **subdomain** like `news.mcleanpackaging.com`: one **CNAME** record named `news`
     pointing to `USERNAME.github.io`.
   - For a **main domain** like `mcleanpackaginghub.com`: four **A** records named `@`
     pointing to `185.199.108.153`, `185.199.109.153`, `185.199.110.153` and `185.199.111.153`,
     plus a **CNAME** named `www` pointing to `USERNAME.github.io`.
4. Wait for GitHub's check to turn green (minutes to a few hours), then tick
   **Enforce HTTPS** on the same Pages settings screen.

The old `github.io` address keeps working and forwards to the new one.

## Everyday changes

- **Change keywords, feeds or companies:** open `config.py` on GitHub, click the
  pencil icon, edit, and click **Commit changes**. The next run uses it.
- **Keep more or fewer days of history:** change `ARCHIVE_DAYS` in `config.py`.
- **Turn the daily runs off:** Actions tab > Daily packaging news > the **...** menu > **Disable workflow**.

Note: GitHub pauses scheduled runs if a repository has no activity for 60 days. The
daily news updates count as activity, so this shouldn't happen, but if runs ever
stop, GitHub shows a button on the Actions tab to turn them back on.
