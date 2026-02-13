const body = document.body;
const toggleSidebarButton = document.getElementById("toggleSidebarButton");
const closeSidebarButton = document.getElementById("closeSidebarButton");
const mobileOverlay = document.getElementById("mobileOverlay");
const mediaQuery = window.matchMedia("(max-width: 1024px)");
const fileInputs = document.querySelectorAll('input[type="file"]');
const appYear = document.getElementById("appYear");

function syncSidebarButtonState() {
  if (!toggleSidebarButton) return;
  const isExpanded = mediaQuery.matches
    ? body.classList.contains("sidebar-open")
    : !body.classList.contains("sidebar-collapsed");
  toggleSidebarButton.setAttribute("aria-expanded", String(isExpanded));
}

function syncFileInputState(input) {
  const hasFile = Boolean(input?.files?.length);
  input?.classList.toggle("text-slate-900", hasFile);
  input?.classList.toggle("text-slate-400", !hasFile);
}

function openSidebar() {
  if (mediaQuery.matches) {
    body.classList.add("sidebar-open");
  } else {
    body.classList.remove("sidebar-collapsed");
    localStorage.setItem("pcd-sidebar-collapsed", "false");
  }
  syncSidebarButtonState();
}

function closeSidebar() {
  if (mediaQuery.matches) {
    body.classList.remove("sidebar-open");
  } else {
    body.classList.add("sidebar-collapsed");
    localStorage.setItem("pcd-sidebar-collapsed", "true");
  }
  syncSidebarButtonState();
}

function toggleSidebar() {
  if (mediaQuery.matches) {
    body.classList.toggle("sidebar-open");
  } else {
    body.classList.toggle("sidebar-collapsed");
    localStorage.setItem(
      "pcd-sidebar-collapsed",
      body.classList.contains("sidebar-collapsed") ? "true" : "false"
    );
  }
  syncSidebarButtonState();
}

const storedState = localStorage.getItem("pcd-sidebar-collapsed");
if (!mediaQuery.matches && storedState === "true") {
  body.classList.add("sidebar-collapsed");
}

syncSidebarButtonState();

if (appYear) {
  appYear.textContent = String(new Date().getFullYear());
}

fileInputs.forEach((input) => {
  syncFileInputState(input);
  input.addEventListener("change", () => syncFileInputState(input));
});

toggleSidebarButton?.addEventListener("click", toggleSidebar);
closeSidebarButton?.addEventListener("click", closeSidebar);
mobileOverlay?.addEventListener("click", closeSidebar);
mediaQuery.addEventListener("change", () => {
  body.classList.remove("sidebar-open");
  if (mediaQuery.matches) {
    body.classList.remove("sidebar-collapsed");
  } else if (localStorage.getItem("pcd-sidebar-collapsed") === "true") {
    body.classList.add("sidebar-collapsed");
  }
  syncSidebarButtonState();
});
