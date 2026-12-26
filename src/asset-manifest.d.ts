declare module 'virtual:asset-manifest' {
  const manifest: Record<string, { size: number; version: string }>;
  export default manifest;
}
