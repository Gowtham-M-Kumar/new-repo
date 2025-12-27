document.addEventListener("DOMContentLoaded", () => {
    const sidebar = document.getElementById("sidebar");
    const toggle = document.getElementById("sidebarToggle");

    /* ---- COLLAPSE / EXPAND ---- */
    toggle.addEventListener("click", () => {
        sidebar.classList.toggle("collapsed");
        
        // Save state to localStorage
        const isCollapsed = sidebar.classList.contains("collapsed");
        localStorage.setItem('sidebarCollapsed', isCollapsed);

        // Close any open submenus
        document.querySelectorAll(".has-sub.open")
            .forEach(item => item.classList.remove("open"));
    });

    /* ---- RESTORE SIDEBAR STATE ---- */
    const savedState = localStorage.getItem('sidebarCollapsed');
    if (savedState === 'true') {
        sidebar.classList.add('collapsed');
    }

    /* ---- SUBMENU LOGIC ---- */
    document.querySelectorAll(".has-sub > a").forEach(item => {
        item.addEventListener("click", (e) => {
            // If collapsed → do not open submenu
            if (sidebar.classList.contains("collapsed")) return;

            e.preventDefault();
            const parent = item.parentElement;
            
            // Close other open submenus
            document.querySelectorAll(".has-sub.open")
                .forEach(openItem => {
                    if (openItem !== parent) {
                        openItem.classList.remove("open");
                    }
                });
            
            parent.classList.toggle("open");
        });
    });

    /* ---- ACTIVE MENU ITEM ---- */
    const currentPath = window.location.pathname;
    document.querySelectorAll('.menu-item a').forEach(link => {
        if (link.href === window.location.href) {
            link.classList.add('active');
        }
    });

    /* ---- MOBILE SUPPORT ---- */
    function handleResize() {
        if (window.innerWidth <= 768) {
            sidebar.classList.add('collapsed');
        }
    }

    window.addEventListener('resize', handleResize);
    handleResize(); // Initial check
});