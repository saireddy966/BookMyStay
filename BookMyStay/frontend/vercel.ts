const backend = new URL(process.env.BOOKMYSTAY_BACKEND_URL ?? '')
if (backend.protocol !== 'https:' || backend.href !== backend.origin + '/') {
  throw new Error('BOOKMYSTAY_BACKEND_URL must be the HTTPS origin of the Django backend.')
}

export const config = {
  rewrites: [
    ...['api', 'admin', 'static'].map(path => ({
      source: '/' + path + '/:rest*',
      destination: backend.origin + '/' + path + '/:rest*',
    })),
    { source: '/((?!api/|admin/|static/).*)', destination: '/index.html' },
  ],
}
