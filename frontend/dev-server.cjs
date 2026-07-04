const path = require("path");

process.env.NEXT_TEST_WASM_DIR = path.join(process.cwd(), "node_modules", "@next", "swc-wasm-nodejs");

const { startServer } = require("next/dist/server/lib/start-server");

startServer({
  dir: process.cwd(),
  isDev: true,
  hostname: "0.0.0.0",
  port: 8501,
  allowRetry: false,
  keepAliveTimeout: undefined,
  minimalMode: false,
  quiet: false
}).catch((error) => {
  console.error(error);
  process.exit(1);
});
