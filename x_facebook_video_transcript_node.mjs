#!/usr/bin/env node
/**
 * Zero-dependency Node.js 20+ client for live per-platform video transcripts:
 * - twitter.video_transcript ($0.96/1K)
 * - facebook.post_transcript ($0.96/1K)
 * - reddit.post_transcript ($0.79/1K)
 * - youtube.transcript / tiktok.transcript / douyin.transcript ($0.56/1K)
 * Captionless long videos route to minute-based ASR ($2.50 / 1,000 min).
 */
const ACTIONS = {
  twitter: "video_transcript",
  facebook: "post_transcript",
  reddit: "post_transcript",
  bilibili: "subtitles",
  youtube: "transcript",
  tiktok: "transcript",
  douyin: "transcript",
  linkedin: "transcript",
};

const [platform, url] = process.argv.slice(2);
const apiKey = process.env.EVERYINFRA_API_KEY;
if (!platform || !url || !apiKey || !ACTIONS[platform]) {
  console.error("Usage: EVERYINFRA_API_KEY=... node x_facebook_video_transcript_node.mjs twitter https://x.com/...");
  process.exit(2);
}

const resp = await fetch("https://api.everyinfra.com/api/v1/social", {
  method: "POST",
  headers: { Authorization: `Bearer ${apiKey}`, "Content-Type": "application/json" },
  body: JSON.stringify({ platform, action: ACTIONS[platform], params: { url } }),
});
if (!resp.ok) {
  console.error("HTTP error:", resp.status);
  process.exit(1);
}
const json = await resp.json();
const segs = json.segments ?? json.data?.segments ?? [];
if (segs.length === 0) {
  console.log(JSON.stringify({ route: "long_video_asr_250_per_1k_min", platform, url }));
} else {
  console.log(JSON.stringify({ route: "native_captions", count: segs.length, preview: segs.slice(0, 3) }, null, 2));
}
