/**
 * SkyStream Dev, which these rooms served before: its apps are Flutter's, whose requests say "Dart/…" (dart:io) where
 * PrahaPlay's never do (OkHttp, Apple's). PrahaPlay may say x-app: prahaplay too. Free of Cloudflare, to be tested alone.
 */
export function notApp(request) {
  if (request.headers.get('x-app') === 'prahaplay') return false;
  return /^Dart\//i.test(request.headers.get('user-agent') || '');
}
