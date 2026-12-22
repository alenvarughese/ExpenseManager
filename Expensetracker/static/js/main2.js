(function($) {

	"use strict";

	var fullHeight = function() {
		$('.js-fullheight').css('height', $(window).height());
		$(window).resize(function(){
			$('.js-fullheight').css('height', $(window).height());
		});
	};
	fullHeight();

	function toggleSidebar() {
		var $sidebar = $('#sidebar');
		var $backdrop = $('#sidebarBackdrop');
		$sidebar.toggleClass('active');

		if (window.innerWidth < 992) {
			$backdrop.toggleClass('show', $sidebar.hasClass('active'));
		} else {
			$backdrop.removeClass('show');
		}
	}

	function closeMobileSidebar() {
		if (window.innerWidth < 992) {
			$('#sidebar').removeClass('active');
			$('#sidebarBackdrop').removeClass('show');
		}
	}

	$('#sidebarCollapse, #mobileSidebarToggle').on('click', function () {
		toggleSidebar();
	});

	$('#sidebarBackdrop, #mobileSidebarClose').on('click', function () {
		closeMobileSidebar();
	});

	$('#sidebar a.nav-link').on('click', function () {
		closeMobileSidebar();
	});

	$(window).on('resize', function () {
		if (window.innerWidth >= 992) {
			$('#sidebarBackdrop').removeClass('show');
		}
	});

	// Click-to-toggle user dropdown for touch devices (mobile/tablet)
	$('#userMenuTrigger').on('click', function (e) {
		e.stopPropagation();
		var $menu = $('#userMenu');
		var isOpen = $menu.toggleClass('open').hasClass('open');
		$(this).attr('aria-expanded', isOpen);
	});

	$(document).on('click', function (e) {
		if (!$(e.target).closest('#userMenu').length) {
			$('#userMenu').removeClass('open');
			$('#userMenuTrigger').attr('aria-expanded', 'false');
		}
	});

})(jQuery);
