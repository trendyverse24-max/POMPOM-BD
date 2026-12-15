<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>POMPOMBD — Admin Panel</title>
  <script src="https://telegram.org/js/telegram-web-app.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>
  <style>
    :root {
      --bg: #0b0b0f;
      --surface: #14141c;
      --surface-2: #1c1c27;
      --surface-3: #252534;
      --border: #2b2b3c;
      --text: #f5f5f7;
      --muted: #9a9ab0;
      --accent: #e50914;
      --accent-hover: #ff1e29;
      --accent-soft: rgba(229, 9, 20, 0.14);
      --success: #16a34a;
      --success-soft: rgba(22, 163, 74, 0.16);
      --warning: #f59e0b;
      --danger: #ef4444;
      --danger-soft: rgba(239, 68, 68, 0.16);
      --radius: 16px;
      --shadow: 0 12px 30px rgba(0, 0, 0, 0.55);
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      -webkit-tap-highlight-color: transparent;
    }

    body {
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
      padding-bottom: 86px;
    }

    /* Header */
    .topbar {
      position: sticky;
      top: 0;
      z-index: 30;
      background: rgba(11, 11, 15, 0.9);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--border);
      padding: 13px 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .brand-badge {
      width: 34px;
      height: 34px;
      border-radius: 10px;
      background: linear-gradient(135deg, #e50914, #ff4d4d);
      color: #fff;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 900;
      font-size: 15px;
      box-shadow: 0 4px 14px rgba(229, 9, 20, 0.4);
    }

    .brand-title {
      font-size: 17px;
      font-weight: 800;
      letter-spacing: 0.3px;
    }

    .brand-sub {
      font-size: 11px;
      color: var(--muted);
      display: block;
    }

    .admin-pill {
      font-size: 11.5px;
      font-weight: 700;
      padding: 5px 10px;
      border-radius: 999px;
      background: var(--accent-soft);
      border: 1px solid rgba(229, 9, 20, 0.35);
      color: #ff6b72;
      white-space: nowrap;
    }

    .container {
      max-width: 780px;
      margin: 0 auto;
      padding: 16px;
    }

    .section {
      display: none;
      animation: fadeIn 0.2s ease;
    }

    .section.active {
      display: block;
    }

    @keyframes fadeIn {
      from { opacity: 0; transform: translateY(4px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .section-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 14px;
      gap: 10px;
    }

    .section-title {
      font-size: 19px;
      font-weight: 800;
    }

    .refresh-btn {
      padding: 7px 12px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      font-size: 12.5px;
      font-weight: 700;
      cursor: pointer;
    }

    .refresh-btn:active {
      transform: scale(0.96);
    }

    /* Stat Cards */
    .stats-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 12px;
      margin-bottom: 18px;
    }

    .stat-card {
      background: linear-gradient(145deg, var(--surface), var(--surface-2));
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px;
      box-shadow: var(--shadow);
      position: relative;
      overflow: hidden;
    }

    .stat-card::after {
      content: "";
      position: absolute;
      right: -18px;
      top: -18px;
      width: 68px;
      height: 68px;
      border-radius: 50%;
      background: var(--accent-soft);
      pointer-events: none;
    }

    .stat-icon {
      font-size: 20px;
      margin-bottom: 8px;
      display: inline-block;
    }

    .stat-value {
      font-size: 26px;
      font-weight: 900;
      line-height: 1.1;
      margin-bottom: 4px;
    }

    .stat-label {
      font-size: 12.5px;
      color: var(--muted);
      font-weight: 600;
    }

    /* Cards & Forms */
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px;
      margin-bottom: 16px;
      box-shadow: var(--shadow);
    }

    .card-title {
      font-size: 15.5px;
      font-weight: 800;
      margin-bottom: 12px;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .form-grid {
      display: grid;
      grid-template-columns: 1fr;
      gap: 11px;
    }

    @media (min-width: 600px) {
      .form-grid.two-col {
        grid-template-columns: 1fr 1fr;
      }
    }

    .input, .select, .textarea {
      width: 100%;
      padding: 12px 14px;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      font-size: 14px;
      outline: none;
      transition: border-color 0.15s ease;
    }

    .input:focus, .select:focus, .textarea:focus {
      border-color: var(--accent);
    }

    .textarea {
      min-height: 120px;
      resize: vertical;
      line-height: 1.5;
    }

    .search-wrap {
      position: relative;
      margin-bottom: 14px;
    }

    .search-wrap span {
      position: absolute;
      left: 14px;
      top: 50%;
      transform: translateY(-50%);
      color: var(--muted);
      font-size: 14px;
      pointer-events: none;
    }

    .search-wrap .input {
      padding-left: 38px;
    }

    .btn {
      padding: 11px 16px;
      border-radius: 12px;
      border: none;
      font-size: 13.5px;
      font-weight: 800;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      transition: opacity 0.15s ease, transform 0.12s ease;
    }

    .btn:active {
      transform: scale(0.97);
    }

    .btn:disabled {
      opacity: 0.55;
      cursor: not-allowed;
    }

    .btn-primary {
      background: var(--accent);
      color: #fff;
      width: 100%;
    }

    .btn-primary:hover {
      background: var(--accent-hover);
    }

    .btn-sm {
      padding: 7px 11px;
      font-size: 12px;
      border-radius: 9px;
    }

    .btn-secondary {
      background: var(--surface-3);
      color: var(--text);
      border: 1px solid var(--border);
    }

    .btn-danger {
      background: var(--danger-soft);
      color: #ff6b6b;
      border: 1px solid rgba(239, 68, 68, 0.3);
    }

    .btn-success {
      background: var(--success-soft);
      color: #4ade80;
      border: 1px solid rgba(22, 163, 74, 0.3);
    }

    /* User List */
    .user-list, .video-list {
      display: flex;
      flex-direction: column;
      gap: 11px;
    }

    .user-item {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 13px 14px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      cursor: pointer;
      transition: border-color 0.15s ease;
    }

    .user-item:hover {
      border-color: #3f3f58;
    }

    .user-left {
      display: flex;
      align-items: center;
      gap: 11px;
      min-width: 0;
    }

    .avatar {
      width: 42px;
      height: 42px;
      border-radius: 12px;
      background: var(--surface-3);
      color: #fff;
      font-weight: 800;
      font-size: 16px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }

    .user-meta {
      min-width: 0;
    }

    .user-name {
      font-size: 14.5px;
      font-weight: 700;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .user-sub {
      font-size: 12px;
      color: var(--muted);
      margin-top: 2px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .badge {
      font-size: 10.5px;
      font-weight: 800;
      padding: 2px 7px;
      border-radius: 6px;
      text-transform: uppercase;
    }

    .badge-blocked {
      background: var(--danger-soft);
      color: #ff6b6b;
    }

    .badge-active {
      background: var(--success-soft);
      color: #4ade80;
    }

    /* Video List */
    .video-item {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 11px;
      display: flex;
      gap: 12px;
      align-items: center;
    }

    .video-thumb {
      width: 106px;
      height: 64px;
      border-radius: 10px;
      object-fit: cover;
      background: var(--surface-3);
      flex-shrink: 0;
    }

    .video-info {
      flex: 1;
      min-width: 0;
    }

    .video-title {
      font-size: 14px;
      font-weight: 700;
      line-height: 1.35;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }

    .video-sub {
      font-size: 11.5px;
      color: var(--muted);
      margin-top: 4px;
    }

    .video-actions {
      display: flex;
      gap: 6px;
      margin-top: 8px;
    }

    /* Broadcast Progress */
    .progress-box {
      margin-top: 12px;
      padding: 12px;
      border-radius: 12px;
      background: var(--surface-2);
      border: 1px solid var(--border);
      font-size: 13px;
      display: none;
    }

    /* Loading & Empty States */
    .state-box {
      text-align: center;
      padding: 38px 16px;
      color: var(--muted);
      font-size: 14px;
      background: var(--surface);
      border: 1px dashed var(--border);
      border-radius: var(--radius);
    }

    .spinner {
      width: 30px;
      height: 30px;
      margin: 0 auto 10px;
      border: 3px solid var(--surface-3);
      border-top-color: var(--accent);
      border-radius: 50%;
      animation: spin 0.75s linear infinite;
    }

    @keyframes spin {
      to { transform: rotate(360deg); }
    }

    /* Bottom Navigation */
    .bottom-nav {
      position: fixed;
      bottom: 0;
      left: 0;
      right: 0;
      z-index: 40;
      background: rgba(16, 16, 23, 0.95);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border-top: 1px solid var(--border);
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      padding: 7px 6px calc(7px + env(safe-area-inset-bottom));
    }

    .nav-btn {
      background: transparent;
      border: none;
      color: var(--muted);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 3px;
      padding: 6px 4px;
      font-size: 11px;
      font-weight: 700;
      cursor: pointer;
      border-radius: 12px;
      transition: color 0.15s ease, background 0.15s ease;
    }

    .nav-btn .nav-icon {
      font-size: 18px;
    }

    .nav-btn.active {
      color: #fff;
      background: var(--accent-soft);
    }

    .nav-btn.active .nav-icon {
      color: var(--accent);
    }

    /* Modals */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      z-index: 70;
      background: rgba(0, 0, 0, 0.78);
      backdrop-filter: blur(5px);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 16px;
    }

    .modal-backdrop.show {
      display: flex;
    }

    .modal {
      width: 100%;
      max-width: 410px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 18px;
      box-shadow: var(--shadow);
    }

    .modal-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 14px;
    }

    .modal-title {
      font-size: 16.5px;
      font-weight: 800;
    }

    .close-btn {
      width: 30px;
      height: 30px;
      border-radius: 50%;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      font-weight: 700;
      cursor: pointer;
    }

    .detail-row {
      display: flex;
      justify-content: space-between;
      padding: 9px 0;
      border-bottom: 1px solid var(--border);
      font-size: 13.5px;
      gap: 10px;
    }

    .detail-row:last-child {
      border-bottom: none;
    }

    .detail-label {
      color: var(--muted);
    }

    .detail-val {
      font-weight: 700;
      text-align: right;
      word-break: break-all;
    }

    /* Unauthorized Screen */
    .unauth-screen {
      display: none;
      max-width: 420px;
      margin: 70px auto;
      padding: 24px;
      text-align: center;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 20px;
    }

    /* Toast */
    .toast {
      position: fixed;
      top: 68px;
      left: 50%;
      transform: translateX(-50%);
      z-index: 90;
      background: #1f2937;
      color: #fff;
      border: 1px solid #374151;
      padding: 10px 16px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: 700;
      box-shadow: 0 10px 25px rgba(0, 0, 0, 0.5);
      display: none;
      white-space: nowrap;
    }
  </style>
</head>
<body>

  <!-- Top Header -->
  <header class="topbar">
    <div class="brand">
      <div class="brand-badge">▶</div>
      <div>
        <div class="brand-title">POMPOMBD ADMIN</div>
        <span class="brand-sub">Telegram Mini App Control</span>
      </div>
    </div>
    <div class="admin-pill" id="adminBadge">Checking...</div>
  </header>

  <!-- Unauthorized Screen -->
  <div class="unauth-screen" id="unauthScreen">
    <div style="font-size: 42px; margin-bottom: 10px;">⛔</div>
    <h2 style="margin-bottom: 8px;">Access Denied</h2>
    <p style="color: var(--muted); font-size: 13.5px; line-height: 1.5;" id="unauthText">
      Your Telegram ID is not authorized to access this Admin Panel.
    </p>
  </div>

  <!-- Main Admin Container -->
  <main class="container" id="mainApp">

    <!-- 1. DASHBOARD SECTION -->
    <section class="section active" id="sec-dashboard">
      <div class="section-header">
        <h2 class="section-title">Dashboard Overview</h2>
        <button class="refresh-btn" onclick="loadAllData()">↻ Refresh</button>
      </div>

      <div class="stats-grid">
        <div class="stat-card">
          <span class="stat-icon">🎬</span>
          <div class="stat-value" id="statTotalVideos">—</div>
          <div class="stat-label">Total Videos</div>
        </div>
        <div class="stat-card">
          <span class="stat-icon">👥</span>
          <div class="stat-value" id="statTotalUsers">—</div>
          <div class="stat-label">Total Users</div>
        </div>
        <div class="stat-card">
          <span class="stat-icon">🆕</span>
          <div class="stat-value" id="statTodayUsers">—</div>
          <div class="stat-label">Today's New Users</div>
        </div>
        <div class="stat-card">
          <span class="stat-icon">🔥</span>
          <div class="stat-value" id="statTodayVideos">—</div>
          <div class="stat-label">Today's New Videos</div>
        </div>
      </div>

      <div class="card">
        <div class="card-title">⚡ Quick Actions</div>
        <div class="form-grid two-col">
          <button class="btn btn-secondary" onclick="switchTab('videos')">➕ Add New Video</button>
          <button class="btn btn-secondary" onclick="switchTab('broadcast')">📢 Send Broadcast</button>
        </div>
      </div>
    </section>

    <!-- 2. USERS SECTION -->
    <section class="section" id="sec-users">
      <div class="section-header">
        <h2 class="section-title">Users (<span id="userCountLabel">0</span>)</h2>
        <button class="refresh-btn" onclick="loadUsers()">↻ Reload</button>
      </div>

      <div class="search-wrap">
        <span>🔍</span>
        <input
          type="text"
          id="userSearchInput"
          class="input"
          placeholder="Search by username or user ID..."
        />
      </div>

      <div id="userListContainer">
        <div class="state-box">
          <div class="spinner"></div>
          <div>Loading users...</div>
        </div>
      </div>
    </section>

    <!-- 3. VIDEOS SECTION -->
    <section class="section" id="sec-videos">
      <div class="section-header">
        <h2 class="section-title">Video Management</h2>
        <button class="refresh-btn" onclick="loadVideos()">↻ Reload</button>
      </div>

      <!-- Add Video Form -->
      <div class="card">
        <div class="card-title">➕ Add New Video</div>
        <form id="addVideoForm" class="form-grid">
          <input type="text" id="vidTitle" class="input" placeholder="Video Title *" required />
          <input type="url" id="vidUrl" class="input" placeholder="Video URL (https://...) *" required />
          <div class="form-grid two-col">
            <input type="url" id="vidThumb" class="input" placeholder="Thumbnail URL (optional)" />
            <select id="vidCategory" class="select">
              <option value="All">All</option>
              <option value="Bangladesh">Bangladesh</option>
              <option value="India">India</option>
              <option value="Pakistan">Pakistan</option>
              <option value="Russia">Russia</option>
              <option value="Colombia">Colombia</option>
              <option value="Chinese">Chinese</option>
              <option value="Viral Shorts">Viral Shorts</option>
              <option value="বাচ্চাদের ভিডিও">বাচ্চাদের ভিডিও</option>
            </select>
          </div>
          <button type="submit" class="btn btn-primary" id="addVideoBtn">Publish Video</button>
        </form>
      </div>

      <!-- Live Search Video -->
      <div class="search-wrap">
        <span>🔍</span>
        <input
          type="text"
          id="videoSearchInput"
          class="input"
          placeholder="Live search video by title..."
        />
      </div>

      <div id="videoListContainer">
        <div class="state-box">
          <div class="spinner"></div>
          <div>Loading videos...</div>
        </div>
      </div>
    </section>

    <!-- 4. BROADCAST SECTION -->
    <section class="section" id="sec-broadcast">
      <div class="section-header">
        <h2 class="section-title">Broadcast Message</h2>
      </div>

      <div class="card">
        <div class="card-title">📢 Send Message to All Active Users</div>
        <p style="font-size: 12.5px; color: var(--muted); margin-bottom: 12px; line-height: 1.5;">
          Sends a Telegram message via Bot API to all non-blocked users in the <strong>users</strong> table. HTML formatting (e.g., <code>&lt;b&gt;bold&lt;/b&gt;</code>) is supported.
        </p>
        <div class="form-grid">
          <textarea
            id="broadcastMsg"
            class="textarea"
            placeholder="Write your announcement message here..."
          ></textarea>
          <button class="btn btn-primary" id="sendBroadcastBtn">🚀 Send to All Users</button>
        </div>
        <div class="progress-box" id="broadcastProgress"></div>
      </div>
    </section>

  </main>

  <!-- Bottom Navigation -->
  <nav class="bottom-nav" id="bottomNav">
    <button class="nav-btn active" data-tab="dashboard" onclick="switchTab('dashboard')">
      <span class="nav-icon">📊</span>
      <span>Dashboard</span>
    </button>
    <button class="nav-btn" data-tab="users" onclick="switchTab('users')">
      <span class="nav-icon">👥</span>
      <span>Users</span>
    </button>
    <button class="nav-btn" data-tab="videos" onclick="switchTab('videos')">
  
