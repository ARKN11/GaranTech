import test from "node:test";
import assert from "node:assert/strict";
import { validateRepairRequest, buildRepairRequestPayload, toLatinDigits } from "../src/validation.js";

const valid = {
  full_name: "Ali Ahmadi",
  phone_number: "09123456789",
  device_type: "LAPTOP",
  brand: "Lenovo",
  model: "ThinkPad T14",
  serial_number: "ABC123456",
  problem_description: "The laptop does not turn on.",
};

test("accepts a valid laptop request", () => {
  assert.deepEqual(validateRepairRequest(valid), {});
});

test("accepts mobile requests with optional fields omitted", () => {
  assert.deepEqual(validateRepairRequest({ ...valid, device_type: "MOBILE", brand: "", serial_number: "" }), {});
});

test("reports missing required fields", () => {
  const errors = validateRepairRequest({ ...valid, full_name: " ", phone_number: "", device_type: "", model: "", problem_description: "" });
  assert.deepEqual(Object.keys(errors).sort(), ["device_type", "full_name", "model", "phone_number", "problem_description"].sort());
});

test("rejects unsupported device types", () => {
  assert.match(validateRepairRequest({ ...valid, device_type: "TABLET" }).device_type, /فقط موبایل یا لپ‌تاپ/);
});

test("accepts Persian and Arabic numerals in phone input", () => {
  assert.deepEqual(validateRepairRequest({ ...valid, phone_number: "۰۹۱۲۳۴۵۶۷۸۹" }), {});
  assert.equal(toLatinDigits("٠٩١٢٣٤٥٦٧٨٩"), "09123456789");
});

test("builds the exact nested API payload and null optional fields", () => {
  const payload = buildRepairRequestPayload({ ...valid, brand: "", serial_number: "" });
  assert.deepEqual(payload, {
    full_name: "Ali Ahmadi",
    phone_number: "09123456789",
    device: { device_type: "LAPTOP", brand: null, model: "ThinkPad T14", serial_number: null },
    problem_description: "The laptop does not turn on.",
  });
});
