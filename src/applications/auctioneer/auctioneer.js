import SvelteApp from "../svelte-app.js";
import AuctioneerShell from "./auctioneer-shell.svelte";
import * as lib from "../../lib.js";
import CONSTANTS from "~/constants.js";

export default class Auctioneer extends SvelteApp {

	static ID = CONSTANTS.MODULE_NAME;

	static SHELL = AuctioneerShell;

	/** @inheritdoc */
	static DEFAULT_OPTIONS = {
		classes: ["item-piles-auctioneer", "item-piles-auctioneer-app"],
		window: {
			resizable: false,
			minimizable: true
		},
		position: {
			width: 1000,
			height: CONSTANTS.AUCTION_UI_HEIGHT
		}
	};

	constructor(options = {}) {
		super({
			id: `${Auctioneer.ID}-${options.auctioneer?.id}-${foundry.utils.randomID()}`,
			window: { title: options.auctioneer?.name ?? "" },
			...options,
		});
		this.actor = options.auctioneer;
	}

	get store() {
		return this.component?.store;
	}

	static async show(options = {}) {
		const app = lib.getActiveApps(`${Auctioneer.ID}-${options.auctioneer.id}`, true);
		if (app) {
			app.bringToFront();
			return;
		}
		return new Promise((resolve) => {
			options.resolve = resolve;
			new this(options).render({ force: true });
		})
	}

	/** @override */
	_onClose(options) {
		super._onClose(options);
		this.options.resolve?.();
	}

	onDropData(data) {
		return this.store?.onDropData(data);
	}

	/** @override */
	_getHeaderControls() {
		const controls = super._getHeaderControls();
		if (!game.user.isGM) return controls;
		const hideLabel = game.settings.get("item-piles", "hideActorHeaderText");
		return [
			{
				icon: "fas fa-user",
				label: hideLabel ? "" : "ITEM-PILES.Inspect.OpenSheet",
				action: "item-piles-open-actor-sheet",
				onClick: () => {
					this.actor.sheet.render(true, { focus: true, bypassItemPiles: true });
				}
			},
			{
				icon: "fas fa-box-open",
				label: hideLabel ? "" : "ITEM-PILES.HUD.Configure",
				action: "item-piles-configure-pile",
				onClick: () => {
					game.itempiles.API.showItemPileConfig(this.actor);
				}
			},
			...controls
		];
	}

}
