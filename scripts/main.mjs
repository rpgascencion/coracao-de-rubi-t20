import { ligarCompatV14 } from "./compat-v14.mjs";

const MODULE_ID = "coracao-de-rubi-t20";

Hooks.once("init", () => {
	ligarCompatV14();
	console.log(`${MODULE_ID} | Jornada Heroica: Coração de Rubi carregada (Foundry v${game.release?.generation ?? "?"})`);
});
