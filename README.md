# Daylist

A task workspace with All, Today, Calendar, and custom folders. Each account has its own private workspace. Select a task to see its details and manage subtasks and notes. Click a task or subtask name to edit it in place; Enter or clicking away saves, and Escape cancels. Date choices save instantly. Click the folder in the details pane to move a task. Press Enter or tap the plus icon to add a task or subtask. Subtasks have independent checkboxes and use the same date picker and shortcuts as tasks. Click a folder's title above the task list to edit it in place. Press Enter or click away to save, or Escape to cancel. Switching between All, Today, folders, and task details does not reload the page. Task and folder changes save in the background; unfinished edits in other forms are preserved. Use the folder menu to change its color instantly. Visible trash icons move tasks, subtasks, and folders to Trash. All, Today, and folders group tasks by date and each save their own order. Drag a task row to rearrange it within a group. Drag subtask rows in task details to save their order in the same way. On touch screens, press and hold a row before dragging; ordinary swipes still scroll. You can also focus a row and use the Up/Down keys. In All or a folder, drop a dated task into No date to clear its deadline. Clearing a repeating task’s date also stops its repetition. Deleted tasks, folders, and subtasks go to Trash, where they can be restored or deleted forever. Trashing a folder leaves its tasks in All; restoring it puts back tasks you have not moved elsewhere.

Click a task date or calendar icon to move it to Today, Tomorrow, Next week (seven days from today), or No date. In the quick-add field, finish a title with today, tomorrow, or next week to see a date suggestion. Dismiss the suggestion to keep the words in the title. Use the flag in task details to mark a task as a priority.

- **Matrix:** organize open tasks by importance and urgency. Tasks are initially sorted using flags and due dates. Drag a card to any quadrant to save your own placement without changing its date or flag. Use the card’s Move menu to move it by keyboard or restore Automatic sorting. Touch users can drag the grip. Filter by folder to focus the board. Click a quadrant title to rename it; Enter or clicking away saves, and Escape cancels. Custom titles are private to your account.
- **Calendar:** see tasks with due dates from all folders, including completed tasks. Filter by folder, browse months, or select a task to open its details. On phones, tap a day’s task count to jump to its deadlines below the calendar. Undated and trashed tasks are excluded.
- **Templates:** find folder and individual task templates above Completed in the sidebar. Edit them like a regular task list: add tasks on the left and select one to edit notes, priority, and subtasks in the detail panel, then save the template. Save an existing folder from its menu or a task from its detail toolbar. Use folder templates in the new-folder dropdown, or use task templates beside Add a task or from Templates. Copies are independent and start unchecked without old dates or repeat schedules; using a task template in Today gives it today’s date. Templates are private to your account.
- **Search:** click the search icon beside the title in All, Today, a folder, or Matrix to find titles, notes, subtasks, and folder names in that view. Press Enter to search.
- **Repeating tasks:** choose a daily, weekly, monthly, or yearly schedule in task details, with an interval from 1 to 365. Completing an occurrence creates the next task with its notes, priority, folder, and fresh subtasks. Dates follow the scheduled cadence and skip missed occurrences; monthly and yearly schedules preserve the original day where possible. An undated task starts today. Clearing its due date stops repetition.

All, Today, and to-do list folders show open tasks. Finished tasks appear in Completed, above Trash in the sidebar. Today shows tasks whose due date matches the configured time zone. Open Theme in the sidebar to choose Light, Dark, or System mode and the original Default theme or a stronger color palette: Clay, Sage, Ocean, Lavender, Rose, or Amber. The color palettes tint the background, sidebar, panels, and controls. Both choices stay in the current browser.

Choose **To-do list** or **Kanban board** when creating a folder, or switch in **Manage folder**. Add tasks directly in any column. Tasks added in Done start completed. Click a column heading to rename it for that folder. Press Enter or click away to save, or Escape to cancel. Drag cards between To-do, Doing, and Done, or use a card’s Move menu. Moving a task to Done completes it, including creating the next occurrence if it repeats. Moving it to To-do or Doing reopens it. A folder remembers each task’s board status when you switch views.

<table>
  <tr>
    <td width="50%" valign="top"><a href="docs/screenshots/daylist-light.jpg"><img src="docs/screenshots/daylist-light.jpg" width="100%" alt="Daylist in light mode showing example tasks grouped by due date, with notes and subtasks open for a selected task"></a></td>
    <td width="50%" valign="top"><a href="docs/screenshots/daylist-dark.jpg"><img src="docs/screenshots/daylist-dark.jpg" width="100%" alt="Daylist in dark mode showing the Studio folder and the calendar for a selected task"></a></td>
  </tr>
</table>

## Install with Docker

1. Download `compose.yaml` from the [latest release](https://github.com/charya-s/daylist/releases/latest) into a new directory.
2. Create a `.env` file next to it and set `DJANGO_SECRET_KEY` to a private random value of at least 50 characters. The app is available on port 8000 at your server's IP address; no hostname configuration is needed. For public access, follow the HTTPS setup below.
3. From that directory, run:

   ```sh
   docker compose up -d
   ```

4. Open `http://YOUR_SERVER_IP:8000` (or http://localhost:8000 on the server itself) and click **Create an account**. Choose a username and password to open your own workspace. Other people can sign up from the same page; each account has its own tasks, folders, subtasks, and notes.

Registration is open to anyone who can reach the app. New usernames can contain up to 15 characters, using letters (A-Z, a-z) and numbers (0-9) only. Passwords must contain at least 14 characters and at least one number. No email address is required. Existing accounts continue to work. If you need an administrator account, you can still run `docker compose exec app python manage.py createsuperuser`.

On Linux or macOS, `openssl rand -hex 32` generates a suitable secret. In PowerShell, use:

```powershell
$bytes = New-Object byte[] 48
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
$rng.GetBytes($bytes)
$rng.Dispose()
[Convert]::ToBase64String($bytes)
```

Save the generated value as `DJANGO_SECRET_KEY=your-generated-value` in `.env` and keep it private. To change your password while signed in, use the profile icon in the sidebar footer. To reset a forgotten password from the server, run `docker compose exec app python manage.py changepassword YOUR_USERNAME`.

### Upgrade

Replace your install's `compose.yaml` with the file from the new release, keeping the same directory and `.env`. Run `docker compose pull` and then `docker compose up -d`. The app applies database migrations at startup. Back up the data volume before upgrading. If upgrading from a version with restricted hostnames, remove `APP_HOSTS` from `.env` to use the new default of accepting any hostname.

### Follow the latest release

To follow new stable releases without changing the version number each time, set the image in your install's Compose file to `ghcr.io/charya-s/daylist:latest`. Keep your existing environment settings, port mapping, and data volume. Run `docker compose pull` and `docker compose up -d` to upgrade. The running app updates when you run these commands.

Numbered image tags remain available if you prefer to stay on a specific version. The release workflow updates `latest` after publishing and testing a release; rerunning an older release does not move it backwards.

### Test locally on Windows

With Python and `uv` installed, open PowerShell in the project directory:

```powershell
$env:DJANGO_SECRET_KEY = 'local-testing-only-' + ('x' * 64)
uv run --with-requirements requirements.txt python manage.py migrate
uv run --with-requirements requirements.txt python manage.py runserver
```

Open `http://localhost:8000`. Keep PowerShell open; Ctrl+C stops the server. Code changes reload automatically, and refreshing shows template changes. Local data is stored in `data/daylist.sqlite3`, separate from the server's Docker volume. This key is only for local testing; use a private random secret on your server.

### Build from source

Use the repository's `compose.yaml` with `docker compose up -d --build`. Copy `.env.example` to `.env` and fill in the secret first.

## Serve it on your domain

Daylist accepts any hostname or IP address by default. To restrict access by hostname, optionally set `APP_HOSTS=tasks.example.com` or a comma-separated list of allowed hostnames and IP addresses. Set `APP_TIME_ZONE` if needed. Point DNS or DDNS to your server. Configure your reverse proxy to handle TLS and HTTP-to-HTTPS redirects, preserve the original host, and overwrite `X-Forwarded-Proto` with the browser-facing scheme. Daylist uses that header to mark cookies Secure for HTTPS requests.

The included Compose file publishes port 8000 on all network interfaces. When using a reverse proxy, keep the backend port private: for a proxy running on the host, change the port mapping to `"127.0.0.1:8000:8000"`. If your proxy runs in Docker on the same server, put it and Daylist on a shared Docker network, remove the `ports` mapping, then point the proxy to Daylist's network name on HTTP port 8000. In Nginx Proxy Manager, enable Force SSL for the proxy host. Keep Daylist's backend port private.

For a proxy running directly on the host, use the loopback mapping above. For example, add this to your host's Caddyfile and reload Caddy:

```caddyfile
tasks.example.com {
    reverse_proxy 127.0.0.1:8000
}
```

Allow inbound ports 80 and 443 for Caddy. Keep port 8000 private. Run `docker compose up -d` after changes to `.env`. Once HTTPS is working, sign in from a second device and confirm the same tasks appear.

The app uses Django sessions, CSRF protection, Argon2id password hashing, and separate shared limits of ten sign-in attempts and ten sign-up attempts per minute per app instance. Run a single app instance with the supplied worker configuration.

## Storage and backups

SQLite lives in the persistent `task_data` volume. For encryption at rest, put Docker's volume storage on an encrypted disk and store backups on encrypted storage. A Docker volume alone does not encrypt its contents.

For a consistent backup on a Linux host, run these commands from the project directory, writing the archive to your encrypted storage. The app is briefly offline.

```sh
docker compose stop app
docker compose run --rm --no-deps -T app tar -C /data -cf - . > /path/on/encrypted-storage/daylist.tar
docker compose start app
```

Keep `.env` separately in secure storage. To test restoration, use a fresh Compose project with a different project name and no running Daylist instance on port 8000. From that project, restore the archive to the fresh volume before starting the app:

```sh
docker compose run --rm --no-deps -T app tar -C /data -xf - < /path/on/encrypted-storage/daylist.tar
docker compose up -d
```

Sign in and confirm that your tasks and dates match the backup.


## Release notes

See [docs/releases](docs/releases) for the changes included in each version.
