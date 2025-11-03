// Переключение между формами с анимацией
const loginTab = document.getElementById("loginTab");
const registerTab = document.getElementById("registerTab");
const loginFormContainer = document.getElementById("loginFormContainer");
const registerFormContainer = document.getElementById("registerFormContainer");

function switchToLogin() {
  loginTab.classList.add("active");
  registerTab.classList.remove("active");

  registerFormContainer.style.opacity = "0";
  setTimeout(() => {
    registerFormContainer.style.display = "none";
    loginFormContainer.style.display = "block";
    setTimeout(() => {
      loginFormContainer.style.opacity = "1";
    }, 50);
  }, 300);
}

function switchToRegister() {
  registerTab.classList.add("active");
  loginTab.classList.remove("active");

  loginFormContainer.style.opacity = "0";
  setTimeout(() => {
    loginFormContainer.style.display = "none";
    registerFormContainer.style.display = "block";
    setTimeout(() => {
      registerFormContainer.style.opacity = "1";
    }, 50);
  }, 300);
}

if (loginTab && registerTab) {
  // Добавляем плавные переходы
  loginFormContainer.style.transition = "opacity 0.3s ease";
  registerFormContainer.style.transition = "opacity 0.3s ease";

  loginTab.addEventListener("click", switchToLogin);
  registerTab.addEventListener("click", switchToRegister);
}

// Обработка форм регистрации и входа
document.addEventListener("DOMContentLoaded", function () {
  const loginForm = document.getElementById("loginForm");
  const registerForm = document.getElementById("registerForm");
  const uploadForm = document.getElementById("uploadForm");

  // Инициализация переключателя форм если он есть на странице
  if (loginTab && registerTab) {
    loginFormContainer.style.transition = "opacity 0.3s ease";
    registerFormContainer.style.transition = "opacity 0.3s ease";

    loginTab.addEventListener("click", switchToLogin);
    registerTab.addEventListener("click", switchToRegister);
  }

  if (loginForm) {
    loginForm.addEventListener("submit", handleLogin);
  }

  if (registerForm) {
    registerForm.addEventListener("submit", handleRegister);
  }

  if (uploadForm) {
    uploadForm.addEventListener("submit", handleUpload);
  }

  // Инициализация графиков если они есть на странице
  initializeCharts();
});

async function handleLogin(e) {
  e.preventDefault();

  const email = document.getElementById("email").value;
  const password = document.getElementById("password").value;

  if (!email || !password) {
    showNotification("❌ Пожалуйста, заполните все поля", "error");
    return;
  }

  const formData = {
    email: email,
    password: password,
  };

  try {
    const response = await fetch("/login", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(formData),
    });

    const result = await response.json();

    if (result.success) {
      showNotification("✅ Вход выполнен успешно!", "success");
      setTimeout(() => {
        window.location.href = result.redirect_url || "/dashboard";
      }, 1000);
    } else {
      showNotification("❌ Ошибка входа: " + result.message, "error");
    }
  } catch (error) {
    console.error("Error:", error);
    showNotification("❌ Ошибка при входе в систему", "error");
  }
}

async function handleRegister(e) {
  e.preventDefault();

  const name = document.getElementById("reg_name").value;
  const email = document.getElementById("reg_email").value;
  const password = document.getElementById("reg_password").value;
  const role = document.getElementById("reg_role").value;

  if (!name || !email || !password || !role) {
    showNotification("❌ Пожалуйста, заполните все поля", "error");
    return;
  }

  const formData = {
    name: name,
    email: email,
    password: password,
    role: role,
  };

  try {
    const response = await fetch("/register", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(formData),
    });

    const result = await response.json();

    if (result.success) {
      showNotification("✅ Регистрация выполнена успешно!", "success");
      setTimeout(() => {
        window.location.href = result.redirect_url || "/dashboard";
      }, 1000);
    } else {
      showNotification("❌ Ошибка регистрации: " + result.message, "error");
    }
  } catch (error) {
    console.error("Error:", error);
    showNotification("❌ Ошибка при регистрации", "error");
  }
}

async function handleUpload(e) {
  e.preventDefault();

  const formData = new FormData();
  const fileInput = document.getElementById("videoFile");
  const progressBar = document.querySelector(".progress-bar");
  const progressContainer = document.querySelector(".progress");

  if (!fileInput.files[0]) {
    showNotification("❌ Пожалуйста, выберите файл", "error");
    return;
  }

  // Проверка типа файла
  const file = fileInput.files[0];
  const validTypes = ["video/mp4", "video/avi", "video/mov", "video/wmv"];
  if (!validTypes.includes(file.type)) {
    showNotification(
      "❌ Пожалуйста, выберите видео файл (MP4, AVI, MOV, WMV)",
      "error"
    );
    return;
  }

  // Проверка размера файла (максимум 100MB)
  if (file.size > 100 * 1024 * 1024) {
    showNotification(
      "❌ Файл слишком большой. Максимальный размер: 100MB",
      "error"
    );
    return;
  }

  formData.append("video", file);

  // Показываем прогресс-бар
  progressContainer.style.display = "block";
  progressBar.style.width = "0%";
  progressBar.textContent = "0%";

  try {
    // Имитация прогресса загрузки
    simulateUploadProgress(progressBar);

    const response = await fetch("/upload", {
      method: "POST",
      body: formData,
    });

    const result = await response.json();

    if (result.success) {
      showNotification(
        "✅ Видео успешно загружено и анализируется!",
        "success"
      );
      setTimeout(() => {
        showResults(result);
      }, 1500);
    } else {
      showNotification("❌ Ошибка загрузки: " + result.error, "error");
    }
  } catch (error) {
    console.error("Error:", error);
    showNotification("❌ Ошибка при загрузке файла", "error");
  } finally {
    setTimeout(() => {
      progressContainer.style.display = "none";
    }, 2000);
  }
}

function simulateUploadProgress(progressBar) {
  let progress = 0;
  const interval = setInterval(() => {
    progress += Math.random() * 10;
    if (progress >= 90) {
      progress = 90;
      clearInterval(interval);
    }
    progressBar.style.width = progress + "%";
    progressBar.textContent = Math.round(progress) + "%";
  }, 200);
}

function showResults(data) {
  const resultsDiv = document.getElementById("results");
  const oceanDiv = document.getElementById("oceanResults");

  if (!resultsDiv || !oceanDiv) return;

  // Показываем OCEAN результаты
  oceanDiv.innerHTML = `
    <h5>📊 OCEAN профиль личности:</h5>
    <div class="row">
      <div class="col-md-6">
        <canvas id="oceanChart" width="400" height="300"></canvas>
      </div>
      <div class="col-md-6">
        <div class="card">
          <div class="card-body">
            <h6>Детальные результаты:</h6>
            <div class="ocean-scores">
              <div class="score-item">
                <span class="trait">Открытость:</span>
                <span class="value">${formatPercent(
                  data.ocean_scores.openness
                )}</span>
                <div class="progress">
                  <div class="progress-bar" style="width: ${
                    data.ocean_scores.openness * 100
                  }%"></div>
                </div>
              </div>
              <div class="score-item">
                <span class="trait">Добросовестность:</span>
                <span class="value">${formatPercent(
                  data.ocean_scores.conscientiousness
                )}</span>
                <div class="progress">
                  <div class="progress-bar" style="width: ${
                    data.ocean_scores.conscientiousness * 100
                  }%"></div>
                </div>
              </div>
              <div class="score-item">
                <span class="trait">Экстраверсия:</span>
                <span class="value">${formatPercent(
                  data.ocean_scores.extraversion
                )}</span>
                <div class="progress">
                  <div class="progress-bar" style="width: ${
                    data.ocean_scores.extraversion * 100
                  }%"></div>
                </div>
              </div>
              <div class="score-item">
                <span class="trait">Доброжелательность:</span>
                <span class="value">${formatPercent(
                  data.ocean_scores.agreeableness
                )}</span>
                <div class="progress">
                  <div class="progress-bar" style="width: ${
                    data.ocean_scores.agreeableness * 100
                  }%"></div>
                </div>
              </div>
              <div class="score-item">
                <span class="trait">Нейротизм:</span>
                <span class="value">${formatPercent(
                  data.ocean_scores.neuroticism
                )}</span>
                <div class="progress">
                  <div class="progress-bar" style="width: ${
                    data.ocean_scores.neuroticism * 100
                  }%"></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    ${
      data.transcription
        ? `
    <div class="row mt-4">
      <div class="col-12">
        <div class="card">
          <div class="card-header">
            <h6>📝 Транскрипция видео:</h6>
          </div>
          <div class="card-body">
            <div class="transcription">${data.transcription}</div>
          </div>
        </div>
      </div>
    </div>
    `
        : ""
    }
  `;

  // Создаем радар-чарт
  createOceanChart(data.ocean_scores);

  resultsDiv.style.display = "block";

  // Плавная прокрутка к результатам
  resultsDiv.scrollIntoView({ behavior: "smooth" });
}

function createOceanChart(scores) {
  const ctx = document.getElementById("oceanChart");
  if (!ctx) return;

  new Chart(ctx.getContext("2d"), {
    type: "radar",
    data: {
      labels: [
        "Открытость",
        "Добросовестность",
        "Экстраверсия",
        "Доброжелательность",
        "Нейротизм",
      ],
      datasets: [
        {
          label: "OCEAN профиль",
          data: [
            scores.openness,
            scores.conscientiousness,
            scores.extraversion,
            scores.agreeableness,
            scores.neuroticism,
          ],
          backgroundColor: "rgba(102, 126, 234, 0.2)",
          borderColor: "rgba(102, 126, 234, 1)",
          borderWidth: 2,
          pointBackgroundColor: "rgba(102, 126, 234, 1)",
          pointBorderColor: "#fff",
          pointHoverBackgroundColor: "#fff",
          pointHoverBorderColor: "rgba(102, 126, 234, 1)",
        },
      ],
    },
    options: {
      scales: {
        r: {
          beginAtZero: true,
          max: 1,
          ticks: {
            stepSize: 0.2,
            callback: function (value) {
              return formatPercent(value);
            },
          },
        },
      },
      plugins: {
        legend: {
          labels: {
            font: {
              size: 12,
            },
          },
        },
        tooltip: {
          callbacks: {
            label: function (context) {
              return `${context.label}: ${formatPercent(context.raw)}`;
            },
          },
        },
      },
    },
  });
}

function initializeCharts() {
  // Инициализация графиков для страницы кандидатов
  const candidateCharts = document.querySelectorAll('[id^="radar-"]');
  candidateCharts.forEach((chart) => {
    const canvasId = chart.id.replace("radar-", "");
    const scoresElement = document.getElementById(`scores-${canvasId}`);

    if (scoresElement) {
      try {
        const scores = JSON.parse(scoresElement.textContent);
        createRadarChart(canvasId, scores);
      } catch (e) {
        console.error("Error parsing scores:", e);
      }
    }
  });
}

function createRadarChart(canvasId, scores) {
  const ctx = document.getElementById(`radar-${canvasId}`);
  if (!ctx) return;

  new Chart(ctx.getContext("2d"), {
    type: "radar",
    data: {
      labels: [
        "Открытость",
        "Добросовестность",
        "Экстраверсия",
        "Доброжелательность",
        "Нейротизм",
      ],
      datasets: [
        {
          label: "OCEAN профиль",
          data: [
            scores.openness,
            scores.conscientiousness,
            scores.extraversion,
            scores.agreeableness,
            scores.neuroticism,
          ],
          backgroundColor: "rgba(54, 162, 235, 0.2)",
          borderColor: "rgba(54, 162, 235, 1)",
          borderWidth: 2,
        },
      ],
    },
    options: {
      scales: {
        r: {
          beginAtZero: true,
          max: 1,
        },
      },
    },
  });
}

function showNotification(message, type = "info") {
  // Создаем уведомление
  const notification = document.createElement("div");
  notification.className = `alert alert-${
    type === "error" ? "danger" : type === "success" ? "success" : "info"
  } alert-dismissible fade show`;
  notification.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    z-index: 9999;
    min-width: 300px;
    max-width: 500px;
    word-wrap: break-word;
  `;
  notification.innerHTML = `
    ${message}
    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
  `;

  document.body.appendChild(notification);

  // Автоматически удаляем через 5 секунд
  setTimeout(() => {
    if (notification.parentNode) {
      notification.parentNode.removeChild(notification);
    }
  }, 5000);
}

// Утилита для форматирования чисел
function formatPercent(value) {
  return (value * 100).toFixed(1) + "%";
}

// Дополнительные утилиты
function formatDate(dateString) {
  const options = {
    year: "numeric",
    month: "long",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  };
  return new Date(dateString).toLocaleDateString("ru-RU", options);
}

// Обработка выхода из системы
function handleLogout() {
  fetch("/logout", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
  })
    .then((response) => response.json())
    .then((data) => {
      if (data.success) {
        showNotification("✅ Вы успешно вышли из системы", "success");
        setTimeout(() => {
          window.location.href = "/";
        }, 1000);
      }
    })
    .catch((error) => {
      console.error("Error:", error);
      showNotification("❌ Ошибка при выходе из системы", "error");
    });
}

// Инициализация tooltips Bootstrap
document.addEventListener("DOMContentLoaded", function () {
  const tooltipTriggerList = [].slice.call(
    document.querySelectorAll('[data-bs-toggle="tooltip"]')
  );
  const tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
    return new bootstrap.Tooltip(tooltipTriggerEl);
  });
});

// Анимации при скролле
function initScrollAnimations() {
  const animatedElements = document.querySelectorAll(
    ".card, .feature-item, .step-item"
  );

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.style.opacity = "1";
          entry.target.style.transform = "translateY(0)";
        }
      });
    },
    { threshold: 0.1 }
  );

  animatedElements.forEach((el) => {
    el.style.opacity = "0";
    el.style.transform = "translateY(30px)";
    el.style.transition = "opacity 0.6s ease, transform 0.6s ease";
    observer.observe(el);
  });
}

// Инициализация анимаций при загрузке
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", initScrollAnimations);
} else {
  initScrollAnimations();
}
