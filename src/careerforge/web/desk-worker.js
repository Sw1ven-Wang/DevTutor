// Keep learning records and authenticated responses out of browser caches.
self.addEventListener("fetch", event => {
  if (event.request.mode !== "navigate" || new URL(event.request.url).pathname !== "/") return;
  event.respondWith(
    fetch(event.request).catch(
      () =>
        new Response(
          '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>DevTutor · 等待连接</title><style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#f7f6f2;color:#171c19;font:14px/1.6 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}main{max-width:380px;padding:32px;background:#fff;border:1px solid rgba(23,28,25,.12);border-radius:14px}h1{margin:0 0 8px;font-size:18px;letter-spacing:-.02em}p{margin:0 0 20px;color:#46504b}a{display:inline-block;padding:8px 14px;border-radius:6px;background:#1f5143;color:#fff;text-decoration:none;font-weight:500}</style></head><body><main><h1>本地学习服务尚未连接</h1><p>启动 <code>careerforge app</code> 或 <code>careerforge desk</code> 后，点击重新连接即可继续学习。</p><a href="/">重新连接</a></main></body></html>',
          {
            status: 503,
            headers: {
              "Content-Type": "text/html; charset=utf-8",
              "Cache-Control": "no-store",
            },
          }
        )
    )
  );
});
