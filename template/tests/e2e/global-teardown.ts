import fs from 'fs';
import path from 'path';
import v8toIstanbul from 'v8-to-istanbul';

interface V8Range {
  startOffset: number;
  endOffset: number;
  count: number;
}

interface V8Function {
  functionName: string;
  ranges: V8Range[];
  isBlockCoverage: boolean;
}

interface V8Entry {
  url?: string;
  scriptId?: string;
  functions?: V8Function[];
}

export default async function globalTeardown(): Promise<void> {
  const v8Dir = path.join(process.cwd(), 'build/test-results/.v8_coverage');
  const lcovPath = path.join(process.cwd(), 'build/test-results/lcov-playwright.info');
  if (!fs.existsSync(v8Dir)) return;

  const bundleFunctionsMap = new Map<string, Map<string, V8Function>>();

  const files = fs.readdirSync(v8Dir);
  for (const file of files) {
    const entries: V8Entry[] = JSON.parse(fs.readFileSync(path.join(v8Dir, file), 'utf-8'));
    for (const entry of entries) {
      if (!entry.url || !entry.functions) continue;

      const filename = entry.url.split('/').pop()?.split('?')[0];
      if (!filename || !filename.endsWith('.js')) continue;

      const bundlePath = path.join(process.cwd(), 'build/static', filename);
      if (!fs.existsSync(bundlePath)) continue;

      if (!bundleFunctionsMap.has(bundlePath)) {
        bundleFunctionsMap.set(bundlePath, new Map<string, V8Function>());
      }
      const fnMap = bundleFunctionsMap.get(bundlePath)!;

      for (const fn of entry.functions) {
        const fnKey = `${fn.functionName}:${fn.ranges.map(r => `${r.startOffset}-${r.endOffset}`).join(';')}`;
        if (!fnMap.has(fnKey)) {
          fnMap.set(fnKey, {
            functionName: fn.functionName,
            isBlockCoverage: fn.isBlockCoverage,
            ranges: fn.ranges.map(r => ({ ...r })),
          });
        } else {
          const existingFn = fnMap.get(fnKey)!;
          for (let i = 0; i < fn.ranges.length; i++) {
            if (existingFn.ranges[i]) {
              existingFn.ranges[i].count = Math.max(existingFn.ranges[i].count, fn.ranges[i].count);
            }
          }
        }
      }
    }
  }

  let lcovContent = '';
  for (const [bundlePath, fnMap] of bundleFunctionsMap.entries()) {
    const mergedFunctions = Array.from(fnMap.values());
    const converter = v8toIstanbul(bundlePath);
    await converter.load();
    converter.applyCoverage(mergedFunctions);

    const istanbulData = converter.toIstanbul() as Record<
      string,
      {
        s?: Record<string, number>;
        statementMap?: Record<string, { start: { line: number; column: number }; end: { line: number; column: number } }>;
      }
    >;
    for (const [filePath, data] of Object.entries(istanbulData)) {
      if (!filePath.includes('frontend/app/')) continue;
      const relPath = path.relative(process.cwd(), filePath);
      const lineHits = new Map<number, number>();

      const statementMap = data.statementMap || {};
      const s = data.s || {};
      for (const [stId, count] of Object.entries(s)) {
        const range = statementMap[stId];
        if (!range || !range.start) continue;
        const lineNum = range.start.line;
        if (lineNum <= 0) continue;
        lineHits.set(lineNum, Math.max(lineHits.get(lineNum) || 0, count));
      }

      const sortedLines = Array.from(lineHits.keys())
        .filter(lineNum => (lineHits.get(lineNum) || 0) > 0)
        .sort((a, b) => a - b);

      if (sortedLines.length === 0) continue;

      lcovContent += `TN:\nSF:${relPath}\n`;
      for (const lineNum of sortedLines) {
        lcovContent += `DA:${lineNum},${lineHits.get(lineNum)}\n`;
      }
      lcovContent += `end_of_record\n`;
    }
  }

  fs.writeFileSync(lcovPath, lcovContent);
}
