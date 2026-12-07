const PHONE_ALLOWED = /^[+\d\s().-]+$/;

export function toLatinDigits(value) {
  return String(value).replace(/[۰-۹٠-٩]/g, (digit) => {
    const code = digit.charCodeAt(0);
    return String(code >= 0x06f0 && code <= 0x06f9 ? code - 0x06f0 : code - 0x0660);
  });
}

export function validateRepairRequest(values) {
  const errors = {};
  const fullName = String(values.full_name ?? "").trim();
  const phone = toLatinDigits(String(values.phone_number ?? "").trim());
  const deviceType = String(values.device_type ?? "").trim();
  const model = String(values.model ?? "").trim();
  const description = String(values.problem_description ?? "").trim();

  if (!fullName) errors.full_name = "نام و نام خانوادگی را وارد کنید.";

  const phoneDigits = phone.replace(/\D/g, "");
  if (!phone) errors.phone_number = "شماره تماس را وارد کنید.";
  else if (!PHONE_ALLOWED.test(phone) || phoneDigits.length < 7 || phoneDigits.length > 15) {
    errors.phone_number = "شماره تماس معتبر نیست. شماره را با ۷ تا ۱۵ رقم وارد کنید.";
  }

  if (!deviceType) errors.device_type = "نوع دستگاه را انتخاب کنید.";
  else if (!["MOBILE", "LAPTOP"].includes(deviceType)) errors.device_type = "فقط موبایل یا لپ‌تاپ قابل ثبت است.";
  if (!model) errors.model = "مدل دستگاه را وارد کنید.";
  if (!description) errors.problem_description = "شرح مشکل دستگاه را وارد کنید.";

  return errors;
}

export function buildRepairRequestPayload(values) {
  return {
    full_name: String(values.full_name ?? "").trim(),
    phone_number: toLatinDigits(String(values.phone_number ?? "").trim()),
    device: {
      device_type: String(values.device_type ?? ""),
      brand: String(values.brand ?? "").trim() || null,
      model: String(values.model ?? "").trim(),
      serial_number: String(values.serial_number ?? "").trim() || null,
    },
    problem_description: String(values.problem_description ?? "").trim(),
  };
}
