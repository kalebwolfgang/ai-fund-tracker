let body = document.querySelector('body');
let main = body.querySelector('main');

let ajaxTag = document.querySelector('meta[name="ajaxurl"]');
let ajaxurl = ajaxTag ? ajaxTag.getAttribute('content') : '/wp-admin/admin-ajax.php';

// Scroll Spy
new Main.ScrollSpy();

// Audiences
new Main.Audiences();

// header
let header = document.querySelector('.header');
if (header) {
	new Main.Header(header);
}

let fundFinderElement = document.querySelector('.fund-finder');
if (fundFinderElement) {
	new Main.FundFinder(fundFinderElement);
}

// Fund Block
let fundBlock = document.querySelector('.fund-block');
if (fundBlock) {
	if (fundBlock.dataset.fundType == 'mutual-funds') {
		new Main.FundOpen(fundBlock);
	} else if (fundBlock.dataset.fundType == 'closed-end-funds') {
		new Main.FundClosed(fundBlock);
	} else if (fundBlock.dataset.fundType == 'sicav') {
		new Main.FundSICAV(fundBlock);
	} else if (fundBlock.dataset.fundType == 'etf') {
		new Main.FundETF(fundBlock);
	}
}

// Fund Listing Block
let fundListingBlock = document.querySelector('.fund-listing-block');
if (fundListingBlock) {
	if (fundListingBlock.dataset.type == 'mutual-funds') {
		new Main.FundsArchiveOpen(fundListingBlock);
	} else if (fundListingBlock.dataset.type == 'closed-end-funds') {
		new Main.FundsArchiveClosed(fundListingBlock);
	} else if (fundListingBlock.dataset.type == 'sicav') {
		new Main.FundsArchiveSICAV(fundListingBlock);
	} else if (fundListingBlock.dataset.type == 'etf') {
		new Main.FundsArchiveETF(fundListingBlock);
	}
}

// fund performance
let fundPerformanceBlocks = document.querySelectorAll('.fund-performance-block')
if (fundPerformanceBlocks.length > 0) {
	for (let i = 0; i < fundPerformanceBlocks.length; i++) {
        new Main.FundPerformance(fundPerformanceBlocks[i]);
    }
}

let menuBarBlock = document.querySelector('.menu-bar-block');
if (menuBarBlock) {
	new Main.MenuBar(menuBarBlock);
}


// Timeline
let timelineBlock = document.querySelector('.timeline-block')
if (timelineBlock) {
	new Main.Timeline(__.dom.findOne('#timeline-slider'));
}

let tabsBlock = document.querySelectorAll('.tabs-block')
if (tabsBlock) {
	for (let i = 0; i < tabsBlock.length; i++) {
        new Main.Tabs(tabsBlock[i]);
    }
}

//old copied over archives
if (body.classList.contains('post-type-archive-insights')) {
	let insightsArchiveList = body.querySelector('.insights-archive-body');
	let insightsArchive = new Main.InsightsArchive(insightsArchiveList);
	insightsArchive.init();
}

if (body.classList.contains('page-template-page-insights-landing')) {
	let insightsList = body.querySelector('.insights-list');
	new Main.InsightsLanding(insightsList);
}

if (body.classList.contains('post-type-archive-news') && main) {
 	new Main.NewsArchive(document.querySelector('.news-list'));
}

if (body.classList.contains('post-type-archive-earnings') && main) {
 	new Main.EarningsArchive(document.querySelector('.earnings-list'));
}

if (body.classList.contains('post-type-archive-annual-reports') && main) {
 	new Main.AnnualReportsArchive(document.querySelector('.annual-reports-list'));
}