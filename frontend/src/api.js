import { API_BASE_URL, API_MODE, REQUEST_ENDPOINT } from "./config.js";

export class ApiError extends Error {
  constructor(message, { kind = "server", status = null, fieldErrors = {} } = {}) {
    super(message);
    this.name = "ApiError";
    this.kind = kind;
    this.status = status;
    this.fieldErrors = fieldErrors;
  }
}

function mockTrackingCode() {
  const alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  const bytes = new Uint8Array(8);
  crypto.getRandomValues(bytes);
  const token = [...bytes].map((byte) => alphabet[byte % alphabet.length]).join("");
  return `GT-${token.slice(0, 4)}-${token.slice(4)}`;
}

async function mockCreateRequest() {
  await new Promise((resolve) => setTimeout(resolve, 850));
  return {
    message: "Request registered successfully.",
    tracking_code: mockTrackingCode(),
    status: "REGISTERED",
    created_at: new Date().toISOString(),
  };
}

function extractFieldErrors(detail) {
  if (!Array.isArray(detail)) return {};
  const result = {};
  const fieldMap = {
    full_name: "full_name",
    phone_number: "phone_number",
    device_type: "device_type",
    brand: "brand",
    model: "model",
    serial_number: "serial_number",
    problem_description: "problem_description",
  };
  for (const item of detail) {
    const path = Array.isArray(item.loc) ? item.loc : [];
    const key = [...path].reverse().find((part) => fieldMap[part]);
    if (key) result[fieldMap[key]] = item.msg || "مقدار واردشده معتبر نیست.";
  }
  return result;
}

async function readError(response) {
  let body = {};
  try {
    body = await response.json();
  } catch {
    body = {};
  }

  if (response.status === 422) {
    throw new ApiError("بعضی از اطلاعات واردشده معتبر نیستند. موارد مشخص‌شده را اصلاح کنید.", {
      kind: "validation",
      status: 422,
      fieldErrors: extractFieldErrors(body.detail),
    });
  }
  if (response.status === 409) {
    throw new ApiError("درخواست به دلیل تعارض با اطلاعات موجود قابل ثبت نیست. اطلاعات واردشده را بررسی کنید یا با پشتیبانی تماس بگیرید.", {
      kind: "conflict",
      status: 409,
    });
  }
  if (response.status === 500) {
    throw new ApiError("خطای داخلی سرور رخ داد. اطلاعات شما ثبت نشده است؛ کمی بعد دوباره تلاش کنید.", {
      kind: "server",
      status: 500,
    });
  }
  throw new ApiError("ثبت درخواست با خطای سرور مواجه شد. کمی بعد دوباره تلاش کنید.", {
    kind: "server",
    status: response.status,
  });
}

export async function createRepairRequest(
  payload,
  { mode = API_MODE, baseUrl = API_BASE_URL, fetchImpl = fetch } = {},
) {
  if (mode === "mock") return mockCreateRequest();

  let response;
  try {
    response = await fetchImpl(`${baseUrl}${REQUEST_ENDPOINT}`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(payload),
    });
  } catch {
    throw new ApiError("ارتباط با سرور برقرار نشد. اتصال اینترنت یا دسترسی به سرور را بررسی کنید.", {
      kind: "network",
    });
  }

  if (!response.ok) return readError(response);
  if (response.status !== 201) {
    throw new ApiError("کد پاسخ موفق سرور با قرارداد Feature 01 مطابقت ندارد.", {
      kind: "contract",
      status: response.status,
    });
  }

  try {
    const result = await response.json();
    if (
      typeof result.message !== "string" ||
      typeof result.tracking_code !== "string" ||
      result.status !== "REGISTERED" ||
      typeof result.created_at !== "string"
    ) {
      throw new ApiError("پاسخ سرور با قرارداد ثبت درخواست سازگار نیست.", {
        kind: "contract",
        status: response.status,
      });
    }
    return result;
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError("پاسخ دریافتی از سرور قابل خواندن نیست.", {
      kind: "contract",
      status: response.status,
    });
  }
}
