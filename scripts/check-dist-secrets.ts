/**
 * 빌드 산출물(dist/)에 API 키로 보이는 문자열이 없는지 검사한다(BR-23, BR-34, NFR-07, 작업 3).
 *
 * 사용: npm run check:dist  (npm run build 다음에 실행. 로컬 전용, build·start에는 넣지 않는다)
 * 테스트: tests/distSecrets.test.ts 가 임시 폴더에 새로 빌드한 뒤 findSecrets 로 검사한다.
 *
 * 패턴 선택 이유:
 * - AIza: Google API 키 형식(AIza + 35자). 접두사만 보면 정상 코드에서도 나올 수 있어 길이까지 본다
 * - sk_: ElevenLabs 키 형식. task_·mask_ 같은 식별자 오탐을 피하려고 앞이 단어 경계이고 뒤가 20자 이상일 때만 본다
 * - xi-api-key: ElevenLabs 인증 헤더 이름. 앱은 ElevenLabs 를 호출하지 않으므로(BR-45) 나오면 안 된다
 * - GEMINI_API_KEY= / ELEVENLABS_API_KEY=: .env 내용이 번들에 섞인 흔적
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export interface SecretPattern {
  name: string;
  regex: RegExp;
}

export interface SecretHit {
  /** 검사한 디렉터리 기준 상대 경로 */
  file: string;
  pattern: string;
}

export const SECRET_PATTERNS: readonly SecretPattern[] = [
  { name: "AIza", regex: /AIza[0-9A-Za-z_-]{35}/ },
  { name: "sk_", regex: /(?<![0-9A-Za-z_])sk_[0-9A-Za-z]{20,}/ },
  { name: "xi-api-key", regex: /xi-api-key/i },
  { name: "GEMINI_API_KEY=", regex: /GEMINI_API_KEY=/ },
  { name: "ELEVENLABS_API_KEY=", regex: /ELEVENLABS_API_KEY=/ },
];

function listFiles(dir: string): string[] {
  const out: string[] = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...listFiles(full));
    else if (entry.isFile()) out.push(full);
  }
  return out;
}

/** dir 아래 모든 파일에서 키 패턴을 찾는다. 결과는 파일 경로 순으로 정렬해 결정적이다. */
export function findSecrets(dir: string): SecretHit[] {
  if (!fs.existsSync(dir) || !fs.statSync(dir).isDirectory()) {
    throw new Error(`dist 디렉터리가 없습니다: ${dir} (먼저 npm run build)`);
  }
  const hits: SecretHit[] = [];
  for (const file of listFiles(dir).sort()) {
    const text = fs.readFileSync(file, "latin1");
    for (const p of SECRET_PATTERNS) {
      if (p.regex.test(text)) hits.push({ file: path.relative(dir, file), pattern: p.name });
    }
  }
  return hits;
}

/* v8 ignore start -- CLI 진입점. 동작은 findSecrets 테스트로 확인한다 */
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const target = path.resolve(process.argv[2] ?? "dist");
  try {
    const hits = findSecrets(target);
    if (hits.length > 0) {
      // 일치한 값은 출력하지 않는다(로그에 키가 남지 않도록)
      for (const h of hits) console.error(`키 패턴 발견: ${h.file} (${h.pattern})`);
      process.exit(1);
    }
    console.log(`키 패턴 없음: ${target}`);
  } catch (err) {
    console.error((err as Error).message);
    process.exit(2);
  }
}
/* v8 ignore stop */
