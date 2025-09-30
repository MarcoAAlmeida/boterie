# Welcome

This is the documentation site for [Boterie](https://boterie-dash.marcoalmeida-dev-br.workers.dev/){target="_blank"} dashboard

Please visit [our github repo](https://github.com/MarcoAAlmeida/boterie_dashboard){target="_blank"}, which was originally based on [atidone repo](https://github.com/atinux/atidone){target="_blank"}

Dashboard is a Nuxt3 app deployed at [NuxtHub](https://admin.hub.nuxt.com/marco-a-almeida/boterie-dash/production){target="_blank"}

Works in cojunction with [Cloudfare Workers](https://dash.cloudflare.com/6adc5558f4a1a795f736e4a2388f7e79/workers-and-pages){target="_blank"}

- [NuxtHub getting started](https://hub.nuxt.com/docs/getting-started){target="_blank"}

- [NuxtUI getting started](https://ui4.nuxt.com/docs/getting-started){target="_blank"}

Currently supports authentication via [github applications](https://github.com/settings/applications/3163833) and [github oauth](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps)

---

## Model

review our [model](/model)

## Codebase Review

### `app` Folder

- **app.config.ts**: Configures UI theme (primary color: emerald), container width, and card layout for Nuxt UI.
- **app.vue**: Main app shell. Handles user session, dark mode toggle, SEO meta tags, and logout logic. Uses Nuxt composables and UI components.
- **assets/main.css**: Imports Tailwind CSS and Nuxt UI styles. Sets a custom sans-serif font.
- **middleware/auth.ts**: Route middleware that redirects unauthenticated users to the homepage.
- **pages/**:
  - `index.vue`: Welcome page describing the demo, hosting, and privacy.
  - `optimistic-todos.vue`: Todo page with optimistic UI updates, uses `auth` middleware for access control.
  - `todos.vue`: (Not fully read, but likely another todo-related page.)
- **queries/todos.ts**: Defines a query for fetching todos using Pinia Colada and Nuxt composables.
- **utils/errors.ts**: Utility to check for Zod validation errors in Nuxt error objects.

### `server` Folder

- **api/auth/github.get.ts**: Handles GitHub OAuth login, sets user session, and redirects to `/todos`.
- **api/todos/**:
  - `index.get.ts`: Returns todos for the logged-in user from the database.
  - `index.post.ts`, `stats.ts`, `[id].delete.ts`, `[id].patch.ts`: Endpoints for creating, updating, deleting, and stats for todos.
- **database/schema.ts**: Defines the `todos` table schema using Drizzle ORM for SQLite.
- **database/migrations/**: Contains SQL migration files and metadata for database versioning.
- **utils/db.ts**: Sets up Drizzle ORM with NuxtHub's D1 database, exports query helpers and types.

### Nuxt Configuration

- **nuxt.config.ts**:
  - **Modules Installed**:
    - `@nuxt/ui` (UI components)
    - `@nuxt/eslint` (Linting)
    - `@nuxthub/core` (NuxtHub integration)
    - `nuxt-auth-utils` (Authentication)
    - `@pinia/nuxt`, `@pinia/colada-nuxt` (State management)
  - **Devtools**: Enabled.
  - **CSS**: Loads `~/assets/main.css`.
  - **Hub**: Database enabled.
  - **ESLint**: Custom stylistic rules.
  - **Middleware**: Custom `auth` middleware for route protection.

### Dependencies (from `package.json`)

- **Core**: `nuxt`, `@nuxt/ui`, `@nuxthub/core`
- **State**: `pinia`, `@pinia/nuxt`, `@pinia/colada`, `@pinia/colada-nuxt`
- **Database**: `drizzle-orm`, `drizzle-kit`
- **Auth**: `nuxt-auth-utils`
- **Validation**: `zod`, `h3-zod`
- **Icons**: `@iconify-json/lucide`, `@iconify-json/simple-icons`
- **Dev**: `@nuxt/devtools`, `@nuxt/eslint`, `eslint`, `typescript`, `wrangler`

## Visual Identity

Light palette

```css
/* CSS HEX */
--saffron: #e3b505ff;
--mauveine: #9000b3ff;
--picton-blue: #3da5d9ff;
--bright-pink-crayola: #f76771ff;
--sea-green: #0a8754ff;
```

Dark palette

```css
/* CSS HEX */
--wenge: #624f51ff;
--indigo: #3c0089ff;
--sapphire: #2459b4ff;
--plum: #96468bff;
--indigo-dye: #083c53ff;
```


