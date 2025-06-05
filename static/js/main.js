// Main JavaScript file for Rice Market
class RiceMarketApp {
  constructor() {
    this.init()
  }

  init() {
    this.bindEvents()
    this.initializeComponents()
  }

  bindEvents() {
    document.addEventListener("DOMContentLoaded", () => {
      this.handleLoginForm()
      this.handleRegisterForm()
      this.handleImagePreview()
      this.handleVideoPreview()
      this.handleLanguageSwitching()
      this.handleMessageAutoRefresh()
      this.handleFavorites()
      this.handleLikes()
      this.handleComments()

      // Debug info
      console.log("Rice Market App initialized")
    })
  }

  // Authentication handling
  handleLoginForm() {
    const loginForm = document.getElementById("loginForm")
    if (loginForm) {
      loginForm.addEventListener("submit", (e) => {
        e.preventDefault()
        this.submitAuthForm(loginForm, "/login/", "loginError")
      })
    }
  }

  handleRegisterForm() {
    const registerForm = document.getElementById("registerForm")
    if (registerForm) {
      console.log("Register form found, setting up handlers")

      // Add real-time validation
      const inputs = registerForm.querySelectorAll("input[required]")
      inputs.forEach((input) => {
        input.addEventListener("blur", () => this.validateField(input))
        input.addEventListener("input", () => this.clearFieldError(input))
      })

      registerForm.addEventListener("submit", (e) => {
        e.preventDefault()
        console.log("Register form submitted")
        this.submitRegisterForm(registerForm)
      })
    } else {
      console.warn("Register form not found")
    }
  }

  validateField(field) {
    const value = field.value.trim()
    let isValid = true
    let errorMessage = ""

    // Clear previous validation state
    field.classList.remove("is-valid", "is-invalid")

    if (field.hasAttribute("required") && !value) {
      isValid = false
      errorMessage = "This field is required"
    } else if (field.type === "email" && value) {
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
      if (!emailRegex.test(value)) {
        isValid = false
        errorMessage = "Please enter a valid email address"
      }
    } else if (field.name === "username" && value) {
      if (value.length < 3) {
        isValid = false
        errorMessage = "Username must be at least 3 characters long"
      } else if (value.length > 30) {
        isValid = false
        errorMessage = "Username must be less than 30 characters"
      }
    } else if (field.name === "password" && value) {
      if (value.length < 6) {
        isValid = false
        errorMessage = "Password must be at least 6 characters long"
      }
    }

    // Apply validation state
    if (isValid && value) {
      field.classList.add("is-valid")
    } else if (!isValid) {
      field.classList.add("is-invalid")
      const feedback = field.nextElementSibling
      if (feedback && feedback.classList.contains("invalid-feedback")) {
        feedback.textContent = errorMessage
      }
    }

    return isValid
  }

  clearFieldError(field) {
    field.classList.remove("is-invalid")
  }

  async submitRegisterForm(form) {
    const submitBtn = form.querySelector('button[type="submit"]')
    const originalText = submitBtn.innerHTML
    const errorDiv = document.getElementById("registerError")
    const successDiv = document.getElementById("registerSuccess")

    console.log("Starting registration submission")

    // Clear previous messages
    if (errorDiv) errorDiv.classList.add("d-none")
    if (successDiv) successDiv.classList.add("d-none")

    // Validate form first
    const inputs = form.querySelectorAll("input[required]")
    let isValid = true

    inputs.forEach((input) => {
      if (!this.validateField(input)) {
        isValid = false
      }
    })

    if (!isValid) {
      console.log("Form validation failed")
      this.showError("registerError", "Please fix the errors above")
      return
    }

    // Disable submit button
    submitBtn.disabled = true
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Registering...'

    try {
      // Get form data
      const formData = new FormData(form)
      const data = {}

      // Convert FormData to object
      for (const [key, value] of formData.entries()) {
        data[key] = value.trim()
      }

      console.log("Sending registration data:", data)

      // Get CSRF token
      const csrfToken = this.getCSRFToken()
      console.log("CSRF Token found:", !!csrfToken)

      // Send request
      const response = await fetch("/register/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken,
        },
        body: JSON.stringify(data),
        credentials: "same-origin",
      })

      console.log("Response status:", response.status)

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const result = await response.json()
      console.log("Registration response:", result)

      if (result.success) {
        // Show success message
        this.showSuccessMessage(result.message || "Registration successful!")

        // Clear form
        form.reset()
        form.querySelectorAll(".is-valid, .is-invalid").forEach((el) => {
          el.classList.remove("is-valid", "is-invalid")
        })

        // Close modal and reload page after delay
        setTimeout(() => {
          const modal = form.closest(".modal")
          if (modal) {
            const bsModal = bootstrap.Modal.getInstance(modal)
            if (bsModal) {
              bsModal.hide()
            }
          }
          window.location.reload()
        }, 1500)
      } else {
        // Show error message
        this.showError("registerError", result.message || "Registration failed")
      }
    } catch (error) {
      console.error("Registration error:", error)
      this.showError("registerError", "Network error. Please try again.")
    } finally {
      // Re-enable submit button
      submitBtn.disabled = false
      submitBtn.innerHTML = originalText
    }
  }

  async submitAuthForm(form, url, errorElementId) {
    const submitBtn = form.querySelector('button[type="submit"]')
    const originalText = submitBtn.innerHTML
    const errorDiv = document.getElementById(errorElementId)
    const successDiv = document.getElementById(errorElementId.replace("Error", "Success"))

    // Clear previous messages
    if (errorDiv) {
      errorDiv.classList.add("d-none")
    }
    if (successDiv) {
      successDiv.classList.add("d-none")
    }

    // Disable submit button to prevent double submission
    submitBtn.disabled = true
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Loading...'

    try {
      // Get form data
      const formData = new FormData(form)

      // Convert FormData to regular object for JSON
      const formDataObj = {}
      for (const [key, value] of formData.entries()) {
        formDataObj[key] = value.trim() // Trim whitespace
      }

      console.log("Sending data:", formDataObj) // Debug log

      // Make the request
      const response = await fetch(url, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": this.getCSRFToken(),
        },
        body: JSON.stringify(formDataObj),
        credentials: "same-origin",
      })

      console.log("Response status:", response.status) // Debug log

      // Check if response is ok
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const data = await response.json()
      console.log("Response data:", data) // Debug log

      if (data.success) {
        // Show success message
        if (successDiv) {
          successDiv.textContent = data.message || "Success!"
          successDiv.classList.remove("d-none")
        } else {
          this.showSuccessMessage(data.message || "Success! Redirecting...")
        }

        // Clear form
        form.reset()
        form.querySelectorAll(".is-valid, .is-invalid").forEach((el) => {
          el.classList.remove("is-valid", "is-invalid")
        })

        // Close modal after delay
        setTimeout(() => {
          const modal = form.closest(".modal")
          if (modal) {
            // Check if bootstrap is defined
            if (typeof bootstrap !== "undefined") {
              const bsModal = bootstrap.Modal.getInstance(modal)
              if (bsModal) {
                bsModal.hide()
              }
            } else {
              console.warn("Bootstrap is not defined. Ensure it is properly loaded.")
            }
          }
          // Reload page
          window.location.reload()
        }, 1500)
      } else {
        this.showError(errorElementId, data.message || "An error occurred")
      }
    } catch (error) {
      console.error("Error:", error)
      this.showError(errorElementId, `Network error: ${error.message}`)
    } finally {
      // Re-enable submit button
      submitBtn.disabled = false
      submitBtn.innerHTML = originalText
    }
  }

  // File preview handling
  handleImagePreview() {
    const imageInputs = document.querySelectorAll('input[type="file"][accept*="image"]')
    imageInputs.forEach((input) => {
      input.addEventListener("change", (e) => {
        this.previewImages(e.target)
      })
    })
  }

  previewImages(input) {
    const files = input.files
    const previewContainer = document.getElementById(input.dataset.previewContainer)

    if (!previewContainer) return

    previewContainer.innerHTML = ""

    Array.from(files).forEach((file, index) => {
      if (index < 8) {
        // Limit to 8 images
        if (this.isValidImageFile(file)) {
          this.createImagePreview(file, previewContainer)
        } else {
          this.showError("imageError", `Invalid file type: ${file.name}`)
        }
      }
    })

    if (files.length > 8) {
      this.showWarning("Only the first 8 images will be uploaded.")
    }
  }

  createImagePreview(file, container) {
    const reader = new FileReader()
    reader.onload = (e) => {
      const div = document.createElement("div")
      div.className = "col-3 mb-2 position-relative"
      div.innerHTML = `
                <img src="${e.target.result}" class="img-thumbnail" style="height: 80px; object-fit: cover; width: 100%;">
                <button type="button" class="btn btn-sm btn-danger position-absolute top-0 end-0" onclick="this.parentElement.remove()">
                    <i class="fas fa-times"></i>
                </button>
            `
      container.appendChild(div)
    }
    reader.readAsDataURL(file)
  }

  handleVideoPreview() {
    const videoInputs = document.querySelectorAll('input[type="file"][accept*="video"]')
    videoInputs.forEach((input) => {
      input.addEventListener("change", (e) => {
        this.previewVideo(e.target)
      })
    })
  }

  previewVideo(input) {
    const file = input.files[0]
    const previewVideo = document.getElementById(input.dataset.preview)

    if (!file || !previewVideo) return

    if (!this.isValidVideoFile(file)) {
      this.showError("videoError", "Invalid video file type.")
      return
    }

    const url = URL.createObjectURL(file)
    previewVideo.src = url
    previewVideo.style.display = "block"

    previewVideo.addEventListener("loadedmetadata", () => {
      const duration = previewVideo.duration
      const durationDiv = document.getElementById("videoDuration")

      if (durationDiv) {
        if (duration > 20) {
          durationDiv.innerHTML =
            '<span class="text-danger"><i class="fas fa-exclamation-triangle"></i> Video is longer than 20 seconds</span>'
        } else {
          durationDiv.innerHTML = `<span class="text-success"><i class="fas fa-check"></i> Duration: ${Math.round(duration)}s</span>`
        }
      }
    })
  }

  // Social features
  handleFavorites() {
    document.addEventListener("click", (e) => {
      if (e.target.matches(".favorite-btn") || e.target.closest(".favorite-btn")) {
        e.preventDefault()
        const btn = e.target.closest(".favorite-btn")
        const productId = btn.dataset.productId

        if (!productId) {
          console.error("Product ID not found")
          return
        }

        this.toggleFavorite(productId, btn)
      }
    })
  }

  async toggleFavorite(productId, btn) {
    try {
      const response = await fetch("/toggle-favorite/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": this.getCSRFToken(),
        },
        body: JSON.stringify({ product_id: productId }),
      })

      const data = await response.json()

      if (data.success) {
        const icon = btn.querySelector("i")
        const isModal = btn.classList.contains("favorite-btn-modal")

        if (data.is_favorite) {
          icon.className = isModal ? "fas fa-heart me-2" : "fas fa-heart text-danger"
          btn.classList.add("favorited")
          btn.title = "Remove from favorites"
          if (isModal) {
            btn.innerHTML = '<i class="fas fa-heart me-2"></i>Remove from Favorites'
          }
          this.showSuccessMessage("Added to favorites!")
        } else {
          icon.className = isModal ? "far fa-heart me-2" : "far fa-heart"
          btn.classList.remove("favorited")
          btn.title = "Add to favorites"
          if (isModal) {
            btn.innerHTML = '<i class="far fa-heart me-2"></i>Add to Favorites'
          }
          this.showSuccessMessage("Removed from favorites!")
        }
      } else {
        this.showError("favoriteError", data.message || "Error updating favorites")
      }
    } catch (error) {
      console.error("Error toggling favorite:", error)
      this.showError("favoriteError", "Network error. Please try again.")
    }
  }

  handleLikes() {
    document.addEventListener("click", (e) => {
      if (e.target.matches(".like-btn") || e.target.closest(".like-btn")) {
        e.preventDefault()
        const btn = e.target.closest(".like-btn")
        const shortId = btn.dataset.shortId
        this.toggleLike(shortId, btn)
      }
    })
  }

  async toggleLike(shortId, btn) {
    try {
      const response = await fetch("/toggle-like/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": this.getCSRFToken(),
        },
        body: JSON.stringify({ short_id: shortId }),
      })

      const data = await response.json()

      if (data.success) {
        const icon = btn.querySelector("i")
        const countSpan = btn.querySelector(".like-count")

        if (data.liked) {
          icon.className = "fas fa-heart text-danger"
        } else {
          icon.className = "far fa-heart"
        }

        if (countSpan) {
          countSpan.textContent = data.like_count
        }
      }
    } catch (error) {
      console.error("Error toggling like:", error)
    }
  }

  handleComments() {
    document.addEventListener("click", (e) => {
      if (e.target.matches(".comment-btn") || e.target.closest(".comment-btn")) {
        e.preventDefault()
        const btn = e.target.closest(".comment-btn")
        const shortId = btn.dataset.shortId
        this.loadComments(shortId)
      }
    })

    // Handle comment form submission
    document.addEventListener("submit", (e) => {
      if (e.target.matches(".comment-form")) {
        e.preventDefault()
        this.submitComment(e.target)
      }
    })
  }

  async loadComments(shortId) {
    try {
      const response = await fetch(`/get-comments/?short_id=${shortId}`)
      const data = await response.json()

      if (data.success) {
        this.displayComments(data.comments, shortId)
      }
    } catch (error) {
      console.error("Error loading comments:", error)
    }
  }

  async submitComment(form) {
    const formData = new FormData(form)
    const shortId = formData.get("short_id")
    const content = formData.get("content")

    if (!content.trim()) {
      this.showError("commentError", "Comment cannot be empty.")
      return
    }

    try {
      const response = await fetch("/add-comment/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": this.getCSRFToken(),
        },
        body: JSON.stringify({ short_id: shortId, content: content }),
      })

      const data = await response.json()

      if (data.success) {
        form.reset()
        this.loadComments(shortId) // Reload comments
      }
    } catch (error) {
      console.error("Error submitting comment:", error)
    }
  }

  // Messaging features
  handleMessageAutoRefresh() {
    // Auto-refresh messages every 30 seconds
    if (window.location.pathname === "/messages/") {
      setInterval(() => {
        const urlParams = new URLSearchParams(window.location.search)
        if (urlParams.get("user")) {
          this.refreshMessages()
        }
      }, 30000)
    }
  }

  async refreshMessages() {
    try {
      const response = await fetch(window.location.href)
      const html = await response.text()
      const parser = new DOMParser()
      const doc = parser.parseFromString(html, "text/html")

      const newMessagesContainer = doc.querySelector(".messages-container")
      const currentMessagesContainer = document.querySelector(".messages-container")

      if (newMessagesContainer && currentMessagesContainer) {
        const currentScrollHeight = currentMessagesContainer.scrollHeight
        currentMessagesContainer.innerHTML = newMessagesContainer.innerHTML

        // Check if new messages were added
        if (currentMessagesContainer.scrollHeight > currentScrollHeight) {
          this.playNotificationSound()
          currentMessagesContainer.scrollTop = currentMessagesContainer.scrollHeight
        }
      }
    } catch (error) {
      console.error("Error refreshing messages:", error)
    }
  }

  playNotificationSound() {
    const audio = new Audio("/static/sounds/notification.mp3")
    audio.play().catch((e) => console.log("Could not play notification sound"))
  }

  // Language switching
  handleLanguageSwitching() {
    const languageForms = document.querySelectorAll('form[action*="set_language"]')
    languageForms.forEach((form) => {
      form.addEventListener("submit", (e) => {
        // Let the form submit naturally to change language
        this.showLoadingOverlay()
      })
    })
  }

  // Subscription handling
  async toggleSubscription(sellerId) {
    try {
      const response = await fetch("/toggle-subscription/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": this.getCSRFToken(),
        },
        body: JSON.stringify({ seller_id: sellerId }),
      })

      const data = await response.json()

      if (data.success) {
        const btn = document.getElementById("subscribeBtn")
        if (btn) {
          const icon = btn.querySelector("i")
          if (data.subscribed) {
            btn.className = "btn btn-subscribe subscribed"
            btn.innerHTML = '<i class="fas fa-check me-2"></i>Subscribed'
            this.showSuccessMessage("Successfully subscribed!")
          } else {
            btn.className = "btn btn-subscribe"
            btn.innerHTML = '<i class="fas fa-plus me-2"></i>Subscribe'
            this.showSuccessMessage("Unsubscribed successfully!")
          }
        }
      } else {
        this.showError("subscriptionError", data.message || "Error updating subscription")
      }
    } catch (error) {
      console.error("Error toggling subscription:", error)
      this.showError("subscriptionError", "Network error. Please try again.")
    }
  }

  // Utility functions
  getCSRFToken() {
    // Try multiple ways to get CSRF token
    let token = null

    // Method 1: From form input
    const tokenInput = document.querySelector("[name=csrfmiddlewaretoken]")
    if (tokenInput) {
      token = tokenInput.value
    }

    // Method 2: From meta tag
    if (!token) {
      const metaToken = document.querySelector('meta[name="csrf-token"]')
      if (metaToken) {
        token = metaToken.getAttribute("content")
      }
    }

    // Method 3: From cookie
    if (!token) {
      const cookies = document.cookie.split(";")
      for (const cookie of cookies) {
        const [name, value] = cookie.trim().split("=")
        if (name === "csrftoken") {
          token = value
          break
        }
      }
    }

    return token || ""
  }

  isValidImageFile(file) {
    const validTypes = ["image/jpeg", "image/jpg", "image/png", "image/gif", "image/webp"]
    return validTypes.includes(file.type) && file.size <= 5 * 1024 * 1024 // 5MB limit
  }

  isValidVideoFile(file) {
    const validTypes = ["video/mp4", "video/avi", "video/mov", "video/webm"]
    return validTypes.includes(file.type) && file.size <= 100 * 1024 * 1024 // 100MB limit
  }

  showError(elementId, message) {
    const errorDiv = document.getElementById(elementId)
    if (errorDiv) {
      errorDiv.textContent = message
      errorDiv.classList.remove("d-none")
      setTimeout(() => errorDiv.classList.add("d-none"), 5000)
    } else {
      console.error(`Error element ${elementId} not found`)
      // Fallback to toast
      this.showToast(message, "error")
    }
  }

  showSuccessMessage(message) {
    // Create a toast notification
    this.showToast(message, "success")
  }

  showToast(message, type) {
    const toast = document.createElement("div")
    toast.className = `toast-notification ${type}`
    toast.innerHTML = `
      <i class="fas ${type === "success" ? "fa-check-circle" : "fa-exclamation-circle"} me-2"></i>
      ${message}
    `

    document.body.appendChild(toast)

    setTimeout(() => {
      toast.classList.add("show")
    }, 100)

    setTimeout(() => {
      toast.classList.remove("show")
      setTimeout(() => {
        toast.remove()
      }, 300)
    }, 3000)
  }

  showWarning(message) {
    console.warn(message)
    // You can implement a warning notification system here
  }

  showLoadingOverlay() {
    const overlay = document.createElement("div")
    overlay.className = "loading-overlay"
    overlay.innerHTML = `
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
        `
    document.body.appendChild(overlay)
  }

  initializeComponents() {
    // Initialize any third-party components or plugins here
    this.initializeTooltips()
    this.initializeModals()
  }

  initializeTooltips() {
    // Initialize Bootstrap tooltips if available
    if (typeof bootstrap !== "undefined") {
      const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
      tooltipTriggerList.map((tooltipTriggerEl) => new bootstrap.Tooltip(tooltipTriggerEl))
    }
  }

  initializeModals() {
    // Initialize any custom modal behavior
    document.addEventListener("click", (e) => {
      if (e.target.matches("[data-modal-trigger]")) {
        const modalId = e.target.dataset.modalTrigger
        const modal = document.getElementById(modalId)
        if (modal && typeof bootstrap !== "undefined") {
          const bsModal = new bootstrap.Modal(modal)
          bsModal.show()
        }
      }
    })
  }
}

// Initialize the application
const app = new RiceMarketApp()

// Make toggleSubscription available globally for backward compatibility
window.toggleSubscription = (sellerId) => app.toggleSubscription(sellerId)
window.app = app // Make app globally available
