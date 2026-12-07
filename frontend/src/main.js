import { createRepairRequest, ApiError } from "./api.js";
import { buildRepairRequestPayload, validateRepairRequest, toLatinDigits } from "./validation.js";

const form = document.querySelector("#repair-form");
const submitButton = document.querySelector("#submit-button");
const formAlert = document.querySelector("#form-alert");
const successPanel = document.querySelector("#success-panel");
const description = document.querySelector("#problem_description");
const descriptionCount = document.querySelector("#description-count");
const fieldNames = ["full_name", "phone_number", "device_type", "model", "problem_description"];
let submitting = false;

function showAlert(message) {
  formAlert.textContent = message;
  formAlert.hidden = false;
}

function clearAlert() {
  formAlert.textContent = "";
  formAlert.hidden = true;
}

function clearFieldError(name) {
  const field = form.elements.namedItem(name);
  const error = document.getElementById(`${name}-error`);
  if (field) field.removeAttribute("aria-invalid");
  if (error) error.textContent = "";
}

function renderFieldErrors(errors) {
  for (const [name, message] of Object.entries(errors)) {
    const field = form.elements.namedItem(name);
    const error = document.getElementById(`${name}-error`);
    if (field && error) {
      field.setAttribute("aria-invalid", "true");
      error.textContent = message;
    }
  }
  const firstInvalid = fieldNames.find((name) => errors[name]);
  if (firstInvalid) form.elements.namedItem(firstInvalid).focus();
}

function setLoading(loading) {
  submitting = loading;
  submitButton.disabled = loading;
  submitButton.classList.toggle("is-loading", loading);
  submitButton.setAttribute("aria-busy", String(loading));
  submitButton.querySelector(".button-label").textContent = loading ? "در حال ثبت درخواست..." : "ثبت درخواست و دریافت کد پیگیری";
}

function formatDate(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat("fa-IR", { dateStyle: "long", timeStyle: "short" }).format(date);
}

function showSuccess(result) {
  document.querySelector("#tracking-code").textContent = result.tracking_code;
  document.querySelector("#request-status").textContent = result.status;
  document.querySelector("#created-at").textContent = formatDate(result.created_at);
  form.closest(".form-layout").hidden = true;
  document.querySelector(".intro").hidden = true;
  successPanel.hidden = false;
  successPanel.focus();
}

function showApiError(error) {
  if (error instanceof ApiError && error.kind === "validation") {
    renderFieldErrors(error.fieldErrors);
    showAlert(error.message);
    return;
  }
  if (error instanceof ApiError && error.kind === "conflict") {
    const serial = form.elements.namedItem("serial_number");
    serial.setAttribute("aria-invalid", "true");
    showAlert(`${error.message} در صورت نیاز شماره سریال را اصلاح کنید یا آن را خالی بگذارید.`);
    serial.focus();
    return;
  }
  showAlert(error instanceof ApiError ? error.message : "خطای پیش‌بینی‌نشده‌ای رخ داد. دوباره تلاش کنید.");
}

for (const name of fieldNames) {
  const field = form.elements.namedItem(name);
  field.addEventListener("input", () => clearFieldError(name));
  field.addEventListener("change", () => clearFieldError(name));
}

description.addEventListener("input", () => {
  descriptionCount.textContent = `${toLatinDigits(description.value).length.toLocaleString("fa-IR")} نویسه`;
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (submitting) return;
  clearAlert();
  for (const name of fieldNames) clearFieldError(name);

  const values = Object.fromEntries(new FormData(form).entries());
  const errors = validateRepairRequest(values);
  if (Object.keys(errors).length) {
    renderFieldErrors(errors);
    showAlert("لطفاً خطاهای فرم را برطرف کنید.");
    return;
  }

  setLoading(true);
  try {
    const result = await createRepairRequest(buildRepairRequestPayload(values));
    showSuccess(result);
  } catch (error) {
    showApiError(error);
  } finally {
    setLoading(false);
  }
});

document.querySelector("#copy-tracking").addEventListener("click", async (event) => {
  const code = document.querySelector("#tracking-code").textContent;
  const button = event.currentTarget;
  try {
    await navigator.clipboard.writeText(code);
    button.textContent = "کپی شد";
  } catch {
    button.textContent = "کپی انجام نشد";
  }
});

document.querySelector("#new-request").addEventListener("click", () => {
  form.reset();
  for (const name of fieldNames) clearFieldError(name);
  clearAlert();
  descriptionCount.textContent = "۰ نویسه";
  successPanel.hidden = true;
  form.closest(".form-layout").hidden = false;
  document.querySelector(".intro").hidden = false;
  document.querySelector("#full_name").focus();
});
