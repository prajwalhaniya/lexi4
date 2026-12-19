// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

const REPOSITORY_URL = 'https://github.com/prajwalhaniya/lexi4';
const BASE_PATH = process.env.DOCS_BASE_PATH ?? '/';

export default defineConfig({
    site: process.env.DOCS_SITE_ORIGIN,
    base: BASE_PATH,
    integrations: [
        starlight({
            title: 'Lexi4',
            description: 'Self-hosted daily learning newsletters written by Claude Code.',
            social: [{ icon: 'github', label: 'GitHub', href: REPOSITORY_URL }],
            editLink: { baseUrl: `${REPOSITORY_URL}/edit/main/docs/` },
            sidebar: [
                {
                    label: 'Getting started',
                    items: [
                        'getting-started/introduction',
                        'getting-started/installation',
                        'getting-started/quick-start',
                    ],
                },
                {
                    label: 'Guides',
                    items: [
                        'guides/claude-code-cli',
                        'guides/api-key',
                        'guides/gmail',
                        'guides/writing-syllabi',
                        'guides/daily-sending',
                        'guides/self-hosting',
                        'guides/troubleshooting',
                    ],
                },
                {
                    label: 'Reference',
                    items: [
                        'reference/commands',
                        'reference/cli',
                        'reference/http-api',
                        'reference/configuration',
                        'reference/syllabus-format',
                        'reference/database',
                    ],
                },
            ],
        }),
    ],
});
