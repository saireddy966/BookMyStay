const backend = new URL(process.env.BOOKMYSTAY_BACKEND_URL ?? '')
if (backend.protocol !== 'https:' || backend.href !== backend.origin + '/') {
  throw new Error('BOOKMYSTAY_BACKEND_URL must be the HTTPS origin of the Django backend.')
}

export const config = {
  rewrites: [
    { source: '/api/:path*', destination: backend.origin + '/api/:path*' },
    { source: '/admin/:path*', destination: backend.origin + '/admin/:path*' },
    { source: '/static/:path*', destination: backend.origin + '/static/:path*' },
    { source: '/((?!api/|admin/|static/).*)', destination: '/index.html' },
  ],
}
