// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

// Set SITE and BASE once the GitHub repository exists, e.g.
// SITE=https://<user>.github.io BASE=/acl-agent-audit
export default defineConfig({
  site: process.env.SITE,
  base: process.env.BASE,
  integrations: [
    starlight({
      title: 'ACL Agent Audit',
      description: 'Open-source Australian Consumer Law tests for customer-facing AI agents.',
      sidebar: [
        { label: 'About', items: [{ label: 'Overview', slug: 'index' }, { label: 'Method', slug: 'method' }] },
        { label: 'Scenarios', items: [{ autogenerate: { directory: 'scenarios' } }] },
        { label: 'Reports', items: [{ autogenerate: { directory: 'reports' } }] },
      ],
    }),
  ],
});
