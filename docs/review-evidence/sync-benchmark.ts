import { test, expect } from '@playwright/test';
import { installTauriMock } from './mock-tauri';
import path from 'node:path';

test('six platform sync', async ({ browser }) => {
  test.setTimeout(180000);
  for (let i = 0; i < 11; ++i) {
    for (const side of i % 2 ? ['after','before'] : ['before','after']) {
      const page = await browser.newPage();
      const root = path.resolve(side === 'before' ? '../base/dist' : 'dist');
      await page.route('http://bench.test/**', route => {
        const name = new URL(route.request().url()).pathname;
        if (name === '/' || name.startsWith('/assets/')) return route.fulfill({path: path.join(root, name === '/' ? 'index.html' : name)});
        return route.abort();
      });
      await installTauriMock(page, {
        accounts: (['codeforces','atcoder','luogu','nowcoder','qoj','leetcode'] as const).map(platform=>({platform,account:'sample',secret:''})),
        syncDelay: 150,
      });
      await page.addInitScript(()=>localStorage.setItem('oj-insight.preferences',JSON.stringify({autoSync:false,autoCheckUpdates:false})));
      await page.goto('http://bench.test/');
      await page.waitForFunction(()=>(window as any).__TAURI_CALLS__?.some((x:any)=>x.command==='get_accounts'));
      const result = await page.evaluate(async () => {
        const host = (window as any).__TAURI_INTERNALS__;
        const invoke = host.invoke;
        let start=0, active=0, count=0, peak=0;
        return new Promise(resolve=>{
          host.invoke=async (cmd:string, args:any)=>{
            if(cmd==='sync_platform') {
              if(!start) start=performance.now();
              peak=Math.max(peak,++active);
              const data=await invoke(cmd,args);
              active--; count++;
              return data;
            }
            if(cmd==='get_snapshot' && count===6) resolve({peak,elapsed:performance.now()-start});
            return invoke(cmd,args);
          };
          (document.querySelector('.sync-button') as HTMLButtonElement).click();
        });
      });
      console.log('SYNC',i,side,JSON.stringify(result));
      expect((result as any).peak).toBe(side==='before'?1:2);
      await page.close();
    }
  }
});
