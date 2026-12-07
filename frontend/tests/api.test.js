import test from "node:test";
import assert from "node:assert/strict";
import { ApiError, createRepairRequest } from "../src/api.js";

const payload = {
  full_name: "Ali Ahmadi",
  phone_number: "09123456789",
  device: {
    device_type: "LAPTOP",
    brand: "Lenovo",
    model: "ThinkPad T14",
    serial_number: "ABC123456",
  },
  problem_description: "The laptop does not turn on.",
};

function response(status, body) {
  return {
    ok: status >= 200 && status < 300,
    status,
    async json() {
      return body;
    },
  };
}

test("processes the complete Feature 01 HTTP 201 response", async () => {
  const result = {
    message: "Request registered successfully.",
    tracking_code: "GT-ABCD-2345",
    status: "REGISTERED",
    created_at: "2026-12-07T20:00:00Z",
  };
  let requestUrl;
  let requestOptions;

  const actual = await createRepairRequest(payload, {
    mode: "real",
    baseUrl: "http://localhost:8067",
    fetchImpl: async (url, options) => {
      requestUrl = url;
      requestOptions = options;
      return response(201, result);
    },
  });

  assert.deepEqual(actual, result);
  assert.equal(requestUrl, "http://localhost:8067/api/v1/requests");
  assert.equal(requestOptions.method, "POST");
  assert.deepEqual(JSON.parse(requestOptions.body), payload);
});

test("maps 422 validation errors for brand and serial_number", async () => {
  await assert.rejects(
    createRepairRequest(payload, {
      mode: "real",
      fetchImpl: async () => response(422, {
        detail: [
          { loc: ["body", "device", "brand"], msg: "Invalid brand" },
          { loc: ["body", "device", "serial_number"], msg: "Invalid serial" },
        ],
      }),
    }),
    (error) => {
      assert.ok(error instanceof ApiError);
      assert.equal(error.kind, "validation");
      assert.deepEqual(error.fieldErrors, {
        brand: "Invalid brand",
        serial_number: "Invalid serial",
      });
      return true;
    },
  );
});

test("keeps the 409 message independent of an assumed conflict cause", async () => {
  await assert.rejects(
    createRepairRequest(payload, {
      mode: "real",
      fetchImpl: async () => response(409, { detail: "Conflict" }),
    }),
    (error) => {
      assert.equal(error.kind, "conflict");
      assert.equal(error.status, 409);
      assert.doesNotMatch(error.message, /serial/i);
      return true;
    },
  );
});

test("shows a dedicated message for HTTP 500", async () => {
  await assert.rejects(
    createRepairRequest(payload, {
      mode: "real",
      fetchImpl: async () => response(500, { detail: "Internal Server Error" }),
    }),
    (error) => {
      assert.equal(error.status, 500);
      assert.match(error.message, /خطای داخلی سرور/);
      return true;
    },
  );
});

test("reports network failures", async () => {
  await assert.rejects(
    createRepairRequest(payload, {
      mode: "real",
      fetchImpl: async () => {
        throw new TypeError("Network unavailable");
      },
    }),
    (error) => {
      assert.equal(error.kind, "network");
      return true;
    },
  );
});

test("rejects a successful response that does not match the contract", async () => {
  await assert.rejects(
    createRepairRequest(payload, {
      mode: "real",
      fetchImpl: async () => response(200, {
        tracking_code: "GT-ABCD-2345",
        status: "REGISTERED",
        created_at: "2026-12-07T20:00:00Z",
      }),
    }),
    (error) => {
      assert.equal(error.kind, "contract");
      assert.equal(error.status, 200);
      return true;
    },
  );
});
