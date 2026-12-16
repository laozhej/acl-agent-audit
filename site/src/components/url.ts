/** Prefix a site-relative path ("scenarios/") with the configured base path. */
export const url = (path = ''): string =>
  `${import.meta.env.BASE_URL.replace(/\/$/, '')}/${path.replace(/^\//, '')}`;
