// Optional isolation-only observer. It neither creates a Session nor calls LLM.
export const name = 'mygal-m22-verify-registry';
export const inject = ['appReady', 'profileContext', 'tools'];

export function apply(ctx) {
  if (ctx.get('profileContext').name !== 'm22-router-test') return;
  const dispose = ctx.get('appReady').onReady(() => {
    const tools = ctx.get('tools');
    const registered = Boolean(tools.get('mygal_strict_delegate'));
    const originalPresent = Boolean(tools.get('delegate'));
    console.log(JSON.stringify({ check: name, registered, originalPresent }));
  });
  ctx.effect(() => dispose, name);
}
