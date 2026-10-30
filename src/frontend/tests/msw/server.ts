import { setupServer } from "msw/node";

/** MSW server for tests. Each test adds the handlers it needs with `server.use(...)`. */
export const server = setupServer();

export const API = "http://api.test";
