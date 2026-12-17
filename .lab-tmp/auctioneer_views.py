"""Lab scenario: exercise the ApplicationV2 auctioneer window and capture README screenshots.

Runs on the dnd5e lab world with Item Piles: D&D 5e. It creates a seller, a bidder and an
auctioneer, checks the ApplicationV2 window (instance lookup, shell mount, size, header controls,
single-instance reopen), posts three auctions, captures the Auctions/Browse/bid views into the
module docs/screenshots and removes everything it created.
"""
from pathlib import Path

MODULE = "item_piles_auctioneer"
APP_PREFIX = "item_piles_auctioneer-"
SHOTS = Path(r"E:\test\foundryvtt\item-piles-auctioneer\docs\screenshots")
READY = (
    f"globalThis.game?.ready && game.modules.get('{MODULE}')?.active"
    " && !!globalThis.game?.itempiles?.API && !!globalThis.game?.itempilesauctioneer"
)
SELLER_NAME = "Aria"
BIDDER_NAME = "Borin"
AUCTIONEER_NAME = "Auctioneer"
ITEMS = [
    {"name": "Longsword +1", "type": "weapon", "price": 250},
    {"name": "Potion of Healing", "type": "consumable", "price": 50},
    {"name": "Steel Shield", "type": "equipment", "price": 100},
]
ENSURE_SCENE = """async () => {
  let scene = game.scenes.current ?? game.scenes.contents[0];
  let createdScene = false;
  if (!scene) {
    scene = await Scene.create({
      name: 'Lab Scene', width: 1200, height: 1200, backgroundColor: '#222222',
      grid: {type: 1, size: 100, distance: 5, units: 'ft'},
    });
    createdScene = true;
  }
  if (!scene.isView) await scene.activate();
  return {scene: scene.id, createdScene};
}"""

CREATE_FIXTURE = """async ({sellerName, bidderName, auctioneerName, items}) => {
  const currency = {pp: 0, gp: 1000, ep: 0, sp: 0, cp: 0};
  const seller = await Actor.create({name: sellerName, type: 'character', system: {currency}});
  const bidder = await Actor.create({name: bidderName, type: 'character', system: {currency}});
  const auctioneer = await Actor.create({name: auctioneerName, type: 'npc'});
  await auctioneer.setFlag('item-piles', 'data', {
    type: 'auctioneer', enabled: true, enableReserveLimit: true,
  });
  const created = await seller.createEmbeddedDocuments('Item', items.map(item => ({
    name: item.name, type: item.type,
    system: {quantity: 1, price: {value: item.price, denomination: 'gp'}},
  })));
  return {seller: seller.id, bidder: bidder.id, auctioneer: auctioneer.id,
    items: created.map(item => item.uuid)};
}"""

FIND_APPS = """() => [...foundry.applications.instances.values()]
  .filter(app => app.id?.startsWith('item_piles_auctioneer-'))
  .map(app => ({id: app.id, cls: app.constructor.name, state: app.state ?? null}))"""

OPEN_AUCTIONEER = """async ({auctioneerId}) => {
  const auctioneer = game.actors.get(auctioneerId);
  const findApps = () => [...foundry.applications.instances.values()]
    .filter(app => app.id?.startsWith('item_piles_auctioneer-'));
  await game.itempiles.API.renderItemPileInterface(auctioneer);
  // Auctioneer.show() is fire-and-forget from the Item Piles hook: the V2 instance appears
  // in foundry.applications.instances on a following tick.
  let apps = findApps();
  for (let i = 0; i < 40 && !apps.length; i++) {
    await new Promise(resolve => setTimeout(resolve, 250));
    apps = findApps();
  }
  if (!apps.length) {
    return {found: false, instances: [...foundry.applications.instances.values()].map(a => a.id),
      windows: Object.values(ui.windows).map(w => w.id)};
  }
  const app = apps[0];
  await new Promise(resolve => setTimeout(resolve, 1000));
  app.setPosition({left: 120, top: 90, width: 1000, height: 612});
  await new Promise(resolve => setTimeout(resolve, 500));
  const el = document.querySelector('.item-piles-auctioneer');
  const rect = el?.getBoundingClientRect();
  return {
    found: true, count: apps.length, id: app.id, cls: app.constructor.name,
    hasComponent: !!app.component, hasStore: !!app.store, state: app.state ?? null,
    rect: rect ? {width: Math.round(rect.width), height: Math.round(rect.height)} : null,
    headerControls: (app._getHeaderControls?.() ?? []).map(c => c.action ?? c.label ?? ''),
    tabs: [...document.querySelectorAll('.item-piles-auctioneer .tabs .tab')].map(t => t.textContent.trim()),
    title: app.title ?? null,
    contentParent: el?.parentElement?.className ?? null,
  };
}"""

DROP_ITEM = """async ({itemUuid}) => {
  const app = [...foundry.applications.instances.values()]
    .find(app => app.id?.startsWith('item_piles_auctioneer-'));
  if (!app) return {ok: false, reason: 'auctioneer application not found'};
  await app.onDropData({uuid: itemUuid, type: 'Item'});
  return {ok: true};
}"""

SET_PRICE = """async ({label, index, value}) => {
  const findTitle = () => [...document.querySelectorAll('.create-auctions-sidebar span.auction-title')]
    .find(el => el.textContent.trim() === label);
  let title = findTitle();
  if (!title) return {ok: false, reason: `label not found: ${label}`};
  let inputs = [...title.parentElement.querySelectorAll('input[type=number]')];
  if (!inputs[index]) {
    title.click();
    await new Promise(resolve => setTimeout(resolve, 500));
    title = findTitle();
    inputs = [...title.parentElement.querySelectorAll('input[type=number]')];
  }
  const input = inputs[index];
  if (!input) return {ok: false, reason: `input not found: ${label}[${index}]`, count: inputs.length};
  input.value = String(value);
  input.dispatchEvent(new Event('input', {bubbles: true}));
  input.dispatchEvent(new Event('change', {bubbles: true}));
  return {ok: true};
}"""

CLICK_TAB = """name => {
  const tab = [...document.querySelectorAll('.item-piles-auctioneer .tabs .tab')]
    .find(el => el.textContent.trim() === name);
  if (!tab) return false;
  tab.click();
  return true;
}"""

FILL_BID = """({index, value}) => {
  const inputs = [...document.querySelectorAll('.item-list-entry-actions .character-currencies input[type=number]')];
  const input = inputs[index];
  if (!input) return {ok: false, reason: `bid input not found: ${index}`, count: inputs.length};
  input.value = String(value);
  input.dispatchEvent(new Event('input', {bubbles: true}));
  input.dispatchEvent(new Event('change', {bubbles: true}));
  return {ok: true};
}"""

CLEAR_NOTIFICATIONS = """() => {
  const box = document.querySelector('#notifications');
  if (box) box.replaceChildren();
  return true;
}"""

EXPAND_PRICE = """async label => {
  const title = [...document.querySelectorAll('.create-auctions-sidebar span.auction-title')]
    .find(el => el.textContent.trim() === label);
  if (!title) return false;
  title.click();
  await new Promise(resolve => setTimeout(resolve, 500));
  return true;
}"""

FIND_SHEETS = """name => {
  const v2 = [...foundry.applications.instances.values()]
    .filter(app => app.document?.name === name && app.rendered)
    .map(app => ({id: app.id, cls: app.constructor.name, api: 'v2'}));
  const v1 = Object.values(ui.windows)
    .filter(app => app.document?.name === name && app.rendered)
    .map(app => ({id: app.id, cls: app.constructor.name, api: 'v1'}));
  return [...v2, ...v1];
}"""

# wait_for_function treats any returned array as truthy, including [], so the waits use booleans.
WAIT_SHEET = """name => {
  const v2 = [...foundry.applications.instances.values()]
    .filter(app => app.document?.name === name && app.rendered);
  const v1 = Object.values(ui.windows).filter(app => app.document?.name === name && app.rendered);
  return v2.length + v1.length > 0;
}"""

WAIT_NO_SHEETS = """name => {
  const v2 = [...foundry.applications.instances.values()]
    .filter(app => app.document?.name === name && app.rendered);
  const v1 = Object.values(ui.windows).filter(app => app.document?.name === name && app.rendered);
  return v2.length + v1.length === 0;
}"""

CLOSE_SHEETS = """async name => {
  const v2 = [...foundry.applications.instances.values()]
    .filter(app => app.document?.name === name && app.rendered);
  for (const sheet of v2) await sheet.close();
  const v1 = Object.values(ui.windows).filter(app => app.document?.name === name && app.rendered);
  for (const sheet of v1) await sheet.close();
  return v2.length + v1.length;
}"""

READ_STATE = """({auctioneerId}) => {
  const auctioneer = game.actors.get(auctioneerId);
  const data = game.itempilesauctioneer.API.getAuctioneerData(auctioneer);
  return {
    flags: (game.user.getFlag('item_piles_auctioneer', 'auctions') ?? []).length,
    auctions: data.auctions.map(auction => ({
      uuid: auction.uuid, startPrice: auction.startPrice,
      currencies: (auction.startPriceData?.currencies ?? []).length,
    })),
  };
}"""


def shot(page, name):
    """Capture the auctioneer window itself, without the rest of the Foundry interface."""
    page.evaluate(CLEAR_NOTIFICATIONS)
    page.wait_for_timeout(200)
    path = SHOTS / f"{name}.png"
    page.locator(".item-piles-auctioneer").first.screenshot(path=str(path))
    return str(path)


def select_actor(page, name):
    """Pick the acting character in the bottom bar, as a user would."""
    page.locator(".item-piles-auctioneer .actor-select .svelte-select").first.click()
    page.locator(".svelte-select-list .item", has_text=name).first.click()
    page.wait_for_function(
        "name => document.querySelector('.item-piles-auctioneer .actor-select')?.textContent.includes(name)",
        arg=name,
        timeout=10000,
    )


def cleanup(page, script, argument=None):
    """Run a cleanup step without hiding the scenario result."""
    try:
        page.evaluate(script, argument) if argument is not None else page.evaluate(script)
    except Exception:  # noqa: BLE001 - cleanup errors must not replace the scenario result
        pass


def run(page, context):
    """Exercise the ApplicationV2 auctioneer window and capture the README screenshots."""
    if context["module"]["id"] != MODULE:
        raise RuntimeError(f"This scenario requires {MODULE}, got {context['module']['id']}")
    page.wait_for_function(READY, timeout=90000)
    world, ids, step, shots = None, None, "setup", {}
    try:
        world = page.evaluate(ENSURE_SCENE)
        page.wait_for_function("id => canvas.ready && canvas.scene?.id === id", arg=world["scene"], timeout=60000)
        step = "fixture"
        ids = page.evaluate(
            CREATE_FIXTURE,
            {
                "sellerName": SELLER_NAME,
                "bidderName": BIDDER_NAME,
                "auctioneerName": AUCTIONEER_NAME,
                "items": ITEMS,
            },
        )
        step = "open"
        opened = page.evaluate(OPEN_AUCTIONEER, {"auctioneerId": ids["auctioneer"]})
        if not opened.get("found"):
            raise RuntimeError(f"the auctioneer application did not open: {opened}")
        if not opened.get("hasComponent") or not opened.get("hasStore"):
            raise RuntimeError(f"the Svelte shell or its store did not mount: {opened}")
        if opened.get("tabs") != ["Browse", "Bids", "Auctions", "Winnings", "Logs"]:
            raise RuntimeError(f"the auctioneer shell is not rendered in the window: {opened}")
        if opened["rect"] != {"width": 1000, "height": 612}:
            raise RuntimeError(f"the window is not 1000x612: {opened['rect']}")
        if "item-piles-open-actor-sheet" not in opened["headerControls"]:
            raise RuntimeError(f"the GM header controls are missing: {opened['headerControls']}")
        step = "reopen"
        # A second show() must bring the existing window forward instead of opening another one.
        page.evaluate(
            "async id => { await game.itempiles.API.renderItemPileInterface(game.actors.get(id)); }",
            ids["auctioneer"],
        )
        page.wait_for_timeout(1000)
        apps = page.evaluate(FIND_APPS)
        if len(apps) != 1:
            raise RuntimeError(f"the auctioneer window is not a single instance: {apps}")
        step = "actor"
        select_actor(page, SELLER_NAME)
        step = "post"
        for index, item in enumerate(ITEMS):
            dropped = page.evaluate(DROP_ITEM, {"itemUuid": ids["items"][index]})
            if not dropped.get("ok"):
                raise RuntimeError(f"the item could not be dropped: {dropped}")
            page.wait_for_function(
                "name => document.querySelector('.create-auctions-sidebar .item-container')?.textContent.includes(name)",
                arg=item["name"],
                timeout=20000,
            )
            # dnd5e currencies are listed as pp, gp, ep, sp, cp: index 1 is the gold coin.
            for label, value in (("Starting Bid", 100), ("Buyout Price", 200), ("Reserve", 200)):
                result = page.evaluate(SET_PRICE, {"label": label, "index": 1, "value": value})
                if not result.get("ok"):
                    raise RuntimeError(f"the {label} field is not available: {result}")
            if index == len(ITEMS) - 1:
                # The last item stays in the sidebar: capture the create-auction view before posting it.
                page.evaluate(EXPAND_PRICE, "Starting Bid")
                shots["create"] = shot(page, "auctioneer-create")
            page.get_by_role("button", name="Post Auctions", exact=True).click()
            page.wait_for_function(
                f"() => (game.user.getFlag('{MODULE}', 'auctions') ?? []).length > {index}", timeout=20000
            )
        state = page.evaluate(READ_STATE, {"auctioneerId": ids["auctioneer"]})
        if state["flags"] != len(ITEMS):
            raise RuntimeError(f"the auctions were not stored: {state}")
        step = "browse"
        if not page.evaluate(CLICK_TAB, "Browse"):
            raise RuntimeError("the Browse tab is not available")
        page.wait_for_function(
            "name => [...document.querySelectorAll('.item-piles-auctioneer .item-list-entry')]"
            ".some(el => el.textContent.includes(name))",
            arg=ITEMS[0]["name"],
            timeout=20000,
        )
        page.wait_for_timeout(500)
        shots["browse"] = shot(page, "auctioneer-browse")
        step = "preview"
        row = page.locator(".item-piles-auctioneer .item-list-entry", has_text=ITEMS[0]["name"]).first
        row.locator(".item-name span").first.click()
        page.wait_for_function(WAIT_SHEET, arg=ITEMS[0]["name"], timeout=15000)
        preview = page.evaluate(FIND_SHEETS, ITEMS[0]["name"])
        page.evaluate(CLOSE_SHEETS, ITEMS[0]["name"])
        page.wait_for_function(WAIT_NO_SHEETS, arg=ITEMS[0]["name"], timeout=10000)
        step = "bid"
        select_actor(page, BIDDER_NAME)
        page.locator(".item-piles-auctioneer .item-list-entry", has_text=ITEMS[0]["name"]).first.click()
        page.wait_for_function("() => !!document.querySelector('.item-list-entry-actions')", timeout=10000)
        filled = page.evaluate(FILL_BID, {"index": 1, "value": 150})
        if not filled.get("ok"):
            raise RuntimeError(f"the bid currency field is not available: {filled}")
        page.wait_for_timeout(500)
        shots["bid"] = shot(page, "auctioneer-bid")
        step = "header"
        # ApplicationV2 folds the extra header controls into the toggleControls context menu.
        page.locator('.item-piles-auctioneer .window-header [data-action="toggleControls"]').click()
        page.locator("#context-menu .context-item", has_text="Open Sheet").click()
        page.wait_for_function(WAIT_SHEET, arg=AUCTIONEER_NAME, timeout=15000)
        actor_sheet = page.evaluate(FIND_SHEETS, AUCTIONEER_NAME)
        page.evaluate(CLOSE_SHEETS, AUCTIONEER_NAME)
        page.wait_for_function(WAIT_NO_SHEETS, arg=AUCTIONEER_NAME, timeout=10000)
        step = "close"
        page.evaluate(
            "() => [...foundry.applications.instances.values()]"
            ".find(app => app.id?.startsWith('item_piles_auctioneer-'))?.bringToFront()"
        )
        page.locator('.item-piles-auctioneer .window-header [data-action="close"]').first.click()
        page.wait_for_function(
            "() => ![...foundry.applications.instances.values()]"
            ".some(app => app.id?.startsWith('item_piles_auctioneer-'))",
            timeout=10000,
        )
        return {
            "opened": opened,
            "state": state,
            "preview": preview,
            "actorSheet": actor_sheet,
            "screenshots": shots,
        }
    except Exception as exc:
        raise RuntimeError(f"[{step}] {exc}") from exc
    finally:
        cleanup(
            page,
            """async () => {
              for (const app of [...foundry.applications.instances.values()]) {
                if (app.id?.startsWith('item_piles_auctioneer-')) await app.close();
              }
              for (const app of Object.values(ui.windows)) {
                if (app.id?.startsWith('item_piles_auctioneer-')) await app.close();
              }
            }""",
        )
        cleanup(
            page,
            f"""async () => {{
              for (const flag of ['auctions', 'bids', 'buyouts']) {{
                await game.user.unsetFlag('{MODULE}', flag);
              }}
            }}""",
        )
        if ids:
            cleanup(page, "async id => { if (id) await game.actors.get(id)?.delete(); }", ids["seller"])
            cleanup(page, "async id => { if (id) await game.actors.get(id)?.delete(); }", ids["bidder"])
            cleanup(page, "async id => { if (id) await game.actors.get(id)?.delete(); }", ids["auctioneer"])
        if world and world["createdScene"]:
            cleanup(
                page,
                """async id => {
                  const scene = game.scenes.get(id);
                  if (scene) await scene.delete();
                }""",
                world["scene"],
            )
