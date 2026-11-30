// Keep learning records and authenticated responses out of browser caches.
self.addEventListener("fetch", event => {
  if (event.request.mode !== "navigate" || new URL(event.request.url).pathname !== "/") return;
  event.respondWith(fetch(event.request).catch(() => new Response(
    '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>DevTutor</title><main><h1>本地学习服务尚未连接</h1><p>启动 DevTutor 服务后，即可继续学习。</p><a href="/">重新连接</a></main></html>',
    {status: 503, headers: {"Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store"}}
  )));
});
