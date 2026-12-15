export const config = {
  rewrites: [
    { source: '/api/:path*', destination: `${process.env.BOOKMYSTAY_BACKEND_URL}/api/:path*` },
    { source: '/admin/:path*', destination: `${process.env.BOOKMYSTAY_BACKEND_URL}/admin/:path*` },
    { source: '/static/:path*', destination: `${process.env.BOOKMYSTAY_BACKEND_URL}/static/:path*` },
    { source: '/((?!api/|admin/|static/).*)', destination: '/index.html' },
  ],
}
