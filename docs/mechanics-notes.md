# Dragon Traveler battle mechanics notes

Everything here was read out of the hideoutgacha.com battle-simulator engine (a transpiled copy of the game's C# battle logic) and its game data (`core.json`, captured 2026-11-28), and cross-checked with dtwiki.org. The engine is not stored in this repo; see `docs/data-sources.md`. "Prop N" means the engine's `EnumProp` id (list in `local/props.txt`). Line numbers refer to the prettier-formatted engine and drift by a few dozen lines between prettier versions, so search for the names instead.

Values that changed in the live game since the data was captured are listed in `overrides/live-overrides.json`.

## Engine basics

- Logic runs in fixed **40 ms frames** (`LogicInterval 40`, fixed-point `FPDouble`). Everything lands on a multiple of 40 ms.
- Battle start: status-enter raises `BattlefieldBegin` (event 1), then `CreateRole` (30) for every unit in creation order. Site entry is the next frame (40 ms) in arena-style modes, which raises `BattleBegin` (4) for player entities, then roles.
- Same-frame order: listeners run by `trigger_order << 20 + UID`. Passives before skill effects; within each, creation order (team, then lineup).
- Useful event ids: 1 BattlefieldBegin, 4 BattleBegin, 6 Attack_Cul_Before (damage about to be calculated), 8 Attack_After, 16 skill release, 17 skill end (`ASkillEnd`), 23 prop changed, 24 timer, 25 BuffAdd, 27 HPEmptyBefore, 30 CreateRole, 34 DieBefore, 36 Role_BirthFinish.
- Action types: 2 damage (Prop_Export), 3 Prop_Modified, 4 AttackState_Add, 5 Buff_Add, 6 Buff_Destroy_Id, 7 Prj_Add, 8 Prj_Destroy, 9 Minion_Call, 15 ASkill_Interrupt, 16 Move, 17/18 ForceTarget, 19 Transformation, 20 Skill_Add, 27 Buff_Dispel, 28 Prop_Modified_EPU (one damage calc only), 29 Play_ASkill, 32 RoleAdd, 35 Slay, 40 ForceHp, 43 Random_Buff_Add, 47 Role_Clone.
- Buff factor types: 1 timed actions, 2 / 17 stat change ("prop;value"), 5 BuffHalo (aura), 12 shield, 15 immunity to tags, 16 BuffTrigger (stat linked to a formula, table `BuffTrigger`).

## Skill timing and attack speed

- Active skills (`ASkill`) are a list of steps; each step has factors with `delay_time`, optional `loop_circle_time` and `exe_num_max`.
- A factor with delay 0 fires on the cast's first tick. With delay d > 0 it fires on tick `ceil(d / (40 * s))`, so for a cast starting at 40 ms the effect lands at `40 + 40 * ceil(d / (40 s))` ms.
- Loop timers drop leftover time each time they fire (`LoopCd.Clean`), so a loop interval is `ceil(interval / (40 s))` whole frames. Example: Poseidon's Ice Age pushes every 100 ms on paper, every 120 ms (3 frames) in practice.
- Passive-skill delays run in real time: `40 * ceil(d / 40)` after the trigger frame.
- **Cast speed** `s = Main_AS (prop 1006) x jitter x (1 + AS%/100)`, or `/ (1 - AS%/100)` when AS% is negative. `GetDeltaMsBySpeed` applies it.
  - `Main_AS` in battle is the hero's base `AtkSpd`, which is 1 for every hero in the data.
  - AS% is prop 151 and is clamped to +/-400 for speed. It holds both out-of-battle sources (gear substats, subclass attributes) and in-battle buffs. Formulas that read `S.P_151` directly (Kurumi's talent) see the unclamped value.
  - Only skills with `attack_speed_flag = 1` on the ASkill scale. When they do, the whole timeline scales: effect timing and the end of the cast (animationstun). Vivienne's possession and Pan Junbao's opening taunt don't scale.
- **Jitter** (prop 27 `AS_Random`) is rolled once per unit at creation, uniform in [0.95, 1.05]. Copies made from a source unit inherit it. The game has no revive action, so it never re-rolls mid-fight. Props 152/153 (min/max) are unused.
- **Team cooldown**: after any ally's non-basic cast, active skills wait that skill's `team_cd` (Thor 500 ms).
- Frame-step costs are not linear: to cut k frames from a wind-up of n frames you need `s >= d / (40 (n - k))`. Talos (400 ms, 10 frames): -1 frame +11.1% AS, -2 +25%, -3 +42.9%, -5 +100%.

## Cooldowns and Haste

- Haste is prop 730 (`SkillCD_Dec0`), base value 100 from `BattleConstAttr`. Cooldowns are divided by `(1 + Haste/100)` (internal factor floored at 0.5), and so is `cd_begin`, the initial cooldown. It applies to every battle-skill type except basic attacks, so Overdrive cooldowns too.
- Gear "Haste" set: +10 per 2 pieces (4 pieces assumed +20). Judgment (Eagle Warrior Portrait) +12. Agility Aura UR +34. One substat line +3.

## Stats

- **In-battle ATK** (prop 61) = `Main_ATK (1001) x (1 + ATK_SkillPercent (120)/100) + 121`. Skill and buff ATK bonuses (Aleph, Morale, Adonai Melek, Rallying Roar, Arcane Duelist...) add together inside prop 120.
- **Main_ATK** (formula 1001001, inputs 101, 78, 104, 105, 102, 103, 110, 111, 112): base ATK x StarMag x role multiplier x (1 + job%) x (1 + ATK%) + flat, then a second % and flat layer.
  - Base ATK at level 1000 (`PostLevel.PostAttr`, by post): post 4 (warrior) 29,702; post 5 (archer) 34,454.
  - Role multiplier (`Heroes.AttrTalent`): Kurumi 1.215, Tohka 1.22.
  - StarMag (`HeroesStar`): star 19 = 2.12.
- **Armor** (prop 62) = main armor x (1 + 420/100) + 421 when prop 420 >= 0, or main armor / (1 + |420|/100) when negative. Defense debuffs sum into 420.
- **DefenseRate** (prop 28) = StarMag x LevelRate (`PostLevel`, 118.8 at level 1000) = about 251.9 at star 19.
- Subclass bonuses: `HeroJob.TransferAttr` (e.g. Sharpshooter 105 ATK_Job +8 and 151 AS +16) and `BattleSkill.attribute` (Scout: `151_65` to `151_83` by level).
- Gear substat lines (`EquipmentsExEntryValue`), value at top quality (Quality 8, ids `xxx6` / `xxx7`): ATK% +6 (prop 102), AS% +6 (151), HP% +6 (302), PDef% +9 (402), MDef% +9 (502), Crit +60 (601, pool A), Crit Resist +60 (602, pool A), Crit Damage +6% (603), Block +60 (621, pool A), Haste +3 (730). The engine reads them from `EquipsList[].EntryList[].ValueId` and adds `Attr / AttrValue` to the hero; the simulator's scenario field `lines` sets them (see Simulator input facts). Gear pieces of the same slot have identical base stats across sets; only the set bonus differs.

## Damage formula

Each damage action has `other_param` (damage type), `other_param2` (formula id in `DamageTypeFunction` -> `UniversalFunction`) and `epu_flag` (1 = can crit, be dodged or blocked).

- **Physical / magic (formula 1)**: value x defense factor x bonus factor x PvP factors x (other small terms).
  - **Bonus factor** `x = S.801 + S.804 - T.901 - T.904` (Bonus Damage + Physical Damage - target Damage Reduction - Physical Damage Immunity, in % points): `1 + x/100` if x >= 0, else `1 / (1 - x/100)`. A unit with little Bonus Damage loses a lot to enemy damage reduction.
  - **Defense factor**: floor `K = 125 x attacker DefenseRate` (about 31.5k at L1000 star 19). If armor >= K: `E = (Armor - K) x (1 - ignore/100) + K`, with `ignore = min(prop 430, prop 431 = 40)` (percentage defense ignore, capped at 40%). Then `E = max(E - Penetration(flat), K)` and the factor is `K / E`. Flat Penetration and target defense debuffs are outside the 40% cap.
  - **Courage vs Justice** (921 vs 923, plus x10 of 931/933): `1 + diff x 0.002`, clamped to [0.87, 1.15]. Hope vs Intelligence (924 vs 922): clamped to [0.91, 1.10]. Howlkin "Belligerence" / "PvP DMG Reduction" feed these.
- **Overdrive (formula 7)**: as formula 1, also x `(1 + (S.810 - T.910)/100)` (Overdrive Damage Boost: Judgment set, Radiant Smite, Holy Grail). Kurumi's Zayins (including Castle Zayins) are basic-attack skills on formula 1, so Overdrive boosts do nothing for them.
- **True (formula 6)**: value x `(1 + (S.803 - T.903)/100)` (Holy vs Holy Res, min 0.05). No defense, bonus, PvP factor, crit, dodge or block.

### Crit, dodge, block

- Crit chance = `clamp((Crit - target Crit Resist) / 1500, 0, 1)`. Crit multiplier = `1.5 + Crit Damage%/100`.
- Dodge chance = `max(0, Dodge - Accuracy) / (that + 3000)`.
- Block chance = `max(0, Block - Break) / 1500` (engine `_RandomBlc`; Block = prop 70 = min(621, 1500) + 624, Break = prop 71 = min(622, 1500) + 625; the Hope / Intelligence term in it is multiplied by 0, so it does nothing). A blocked non-crit is multiplied by `0.7 / (1 + Block Effect/100)` (prop 623 `dEfct`, 0 on every 30M meta unit). A blocked **crit** keeps only part of the crit bonus: `base x (0.4 x (m - 1) + 0.7) / (1 + Block Effect/100)` with m the crit multiplier, so a blocked crit at m = 2.0 deals 1.1x base instead of 2.0x (-45%), at m = 2.5 1.3x instead of 2.5x (-48%) (`_GetValueByEpuFlagCDB`).
- Damage type ids on hits (`damageTypeId`): 1 physical, 2 magic, 6 true, 7 physical Overdrive (formula 7), 8 magic Overdrive (formula 8). Physical uses Armor (prop 62, personal % 402, ignore 430 / cap 431, immunity 904); magic uses Magic Resist (prop 63, personal % 502, ignore 530 / cap 531, immunity 905). Both subtract the attacker's flat Penetration (prop 64) after the ignore step (formulas 1001 / 1002).
- Note 8 = guaranteed crit, checked before dodge, so it also can't be dodged (Tohka at 1,000 Spiritual Power). Note 9 = guaranteed dodge (no source in the data).
- A dodged hit deals 0 but `Attack_After` still fires; `Buff_Add` actions run regardless of hit or miss (Kotori's Ignite lands through dodge).

## Buffs

- `gain_debuff` category: 1 hidden/neutral, 2 buff, 3 debuff, 4 unique status (Awakening), 5 stat buff (Attack Boost, Physical Defense Up, Attack Speed Up and "Major" versions), 6 stat debuff.
- `Buff_P_10001` counts category-2 buffs on the unit, one per buff regardless of stacks. Used by Arcane Duelist and Lord. Morale, Fervor, Ophelia's Sanctuary and Xuan Wu's Mystic Sun count; stat buffs, shields, Grace, Awakening don't.
- `BuffAdd` (event 25) fires on a fresh add **and** on a refresh/overlay of an existing buff. So "when inflicting X" triggers on every application (Kotori's diamond defense shred stacks on every Burn).
- Dispel needs `couldBeDispel`, the dispeller's power >= the buff's `dispel_power`, and a matching category list (Lord dispels categories 2 and 5).
- `mutex_type 7` = combo (e.g. Burn combines with its partner debuff). `destroy_event 1` = buff dies with its caster.
- Notes 27 (HP lock) and 28 (immune to cost) block `HPEmptyBefore`; note 29 = immune to HP gain (Kotori), bypassed by ForceHp and Max-HP reset.
- `Prop_Modified_EPU` (action 28) on event 6 changes a prop for that one damage calculation. `select_target_point` 2 = attacker, 3 = target.

## Projectiles and movement

- Projectile tags 1 and 2 are interceptable. Interceptors: Caesar, Honoka, Tohka's barrier (tags 1 or 2), Pan Junbao (tag 2). Kurumi's clone bullets are tagged 1 and 2.
- `UniversalMove` move types include 9 Traction (pull) and 10 (knockback-style). Repeated pushes replace the running one. Push duration is divided by `(1 + Repel resist (752)/100)`, not by attack speed.

## Wild Spirit Rage

- Rage cap 1000. Rage gained = 15 per 1% of Max HP lost (prop 966), including self-inflicted ForceHp costs (Kurumi's bullets). Rage on attack (965) is 0.
- Wild drains 4.5 Rage per tick every frame (6 for one range type), so a full bar lasts about 8.9 s. Rage still accrues during Wild, which extends it.

## Start-of-battle ordering

Four groups: battle-start passives at 0 ms; site-entry passives at 40 ms; fixed-delay passives (33 ms to 12 s); auto-cast skills that start casting at 40 ms and land per the cast formula above. Only the last group moves with attack speed or jitter. All Noble Phantasm start effects are passives. A full table is in the Discord write-up (auto-cast start skills) and can be regenerated with `analysis/startfx.py`, `startcasts.py`, `passtime.py`.

## Unit notes

**Kurumi** (hero 5611)
- Basic attacks 66.7% / 75% (1,333 / 1,500 ms). Zafkiel's Bullets cost 30% current HP each: Zayin (skill_type 1, counts as a basic attack, pierces, cd 4 s), Aleph (+ATK, +AS, stacks 3, 6 s, cd 9 s), Dalet (heal 30%, +300 Rage, cd 12 s).
- Time-Eating Castle: 10 s; basic attacks become Zayins (1,333 ms base cast, AS-scaled), 100% damage reduction, no bullets; triggers Aleph and Dalet after 4 s (and immediately if in Wild).
- Talent: Bonus Damage += 0.5 x raw prop 151 (`BuffTrigger 561113401`). Wild: +27.2% defense ignore.
- Clones: one per basic-attack-type hit per enemy hit while in Wild (pskill 56114001 on Attack_After); a random one of 16 short buffs fires one interceptable bullet 0.5 s later: true damage 5% target Max HP, capped at 75% ATK (live values). Clones don't spawn clones.
- D6 Eclipse Shadow Clones: x1.3 via marker buff 95611201, which only lasts 4 s in the data (suspected bug).

**Tohka** (hero 4614)
- Basic attacks 50% / 75% (1,000 / 1,500 ms). Halvanhelev (Overdrive, cd 18 s, cast 4,633 ms not AS-scaled): 3 waves at about 1.07 / 1.53 / 2.13 s, each 960% x (1 + 0.7% x Spiritual Power) at max level (23,040% total at 1,000 SP); in Grace each wave adds true damage 7% current HP (cap 175% ATK).
- Twin Slash (cd 12 s): 640%, +2 Awakening, then one Enhanced Basic Attack per Awakening consumed (max 9), 640% x (1 + 0.2% SP). In the data only one of the two enhanced variants has a damage action.
- Spiritual Power: +40 per Awakening, +20 per Blessing (live). Talent L4 in the data (`46141006`): when Twin Slash ends with SP >= 800, Overdrive cooldown -1 s and +1 layer of buff 102 "next Overdrive cost -1" (stacks to 10). The wiki says Twin Slash and barrier are both needed; the data only checks Twin Slash. Awakening comes from any ally Overdrive, including her own. At 1,000 SP: guaranteed crits (note 8) and control immunity.
- ASkill priority (data): Halvanhelev 5 > Spiritual Power Barrier (`46145001`) 4 > Twin Slash (`46143001`) 3 > Enhanced Basic Attacks (`46143002/3`) 2 > basics 1. Kurumi: Overdrive 5 > Zayin / Aleph / Dalet 3 > basics 1.
- Her Enhanced Basic Attacks give blessings to other allies, not herself; on her own she gets blessings only from her barrier and Dragonmight. Grace = holding Morale and Fervor at once; ends after Halvanhelev.

**Kotori** (hero 1610): note 29 heal immunity; self-heal is ForceHp (unaffected by healing amp/reduction); Regeneration Form removes Spiritual Power regen; diamond Burn shred (`16101217`, -2% PDef/MDef and -1% Healing Received per stack, 50 stacks) is permanent, undispellable, persists after her death, and stacks on every Burn application.

**Mimir** (hero 5606, archer, Sanctum Glory / Arcane Wisdom; live text from dtwiki 2026-12-06): Overdrive Cyclone Slash 20 x 27.5-47.5% ATK to one target + 220-380% area, each hit + 44-46% of her current shield; gains Shield of Wisdom stacks (talent: +1, and each Timewheel hit cuts Cyclone Slash cd by 0.3 s). Timewheel (Ultimate) 162-258% out and back; in {grace} (Morale + Fervor at once) it adds 108-172% of current shield per hit, and Whirling Twin Blades gives 8 s of 8-hit basic attacks. Secret: +25-57% AS, +250-570 Crit, an extra Timewheel per ally Overdrive (Awakening). Own NP Flask of the Well of Wisdom (rank 1): Physical Defense Ignore, control immunity and debuff removal on entering grace; higher ranks add Shield of Wisdom on Timewheel and true damage. Star Crystal Greatsword (the site's pick): +8.8% ATK / PDef / MDef, +more per 10 s survived (cap +26.4%).
- Morale / Fervor sources for grace (dtwiki text): Morale: Caesar (Servant's Rally, allies in a straight line behind him, + shield 16-24% of his Max HP), Gabriell (start of battle, self + 2 allies, Sanctum first), Melina, Brynhild (self), Lancelot (self), Guna (self), Jormungandr (self), Chiron (target ally, costs 30% HP). Fervor: Lorillin (self + 1 ally, Sanctum first), Goren (area around an ally), Apollo (2 nearest allies, on crits vs max-stack sigil), Athena / Helveil / Brynhild / Dwarven Cannoneer (self), Ophelia at Divinity 6. Both: Scheherazade's Wish Granted (15% at rank 1), Xuan Wu (shielded allies, see Tohka's supports). Simulator slugs: `gabriell`, `lorillin`, `tamamo`.

**Drake** (hero 4613, warrior, Otherworld / Arcane Wisdom, simulator date 2026-10-22; dtwiki marks him not global with no release date; the flag is usually right but not always, see findings "dtwiki's global flag"). Live text: every 6 s a {summon} bomb appears next to a random enemy (inherits his stats); his Ultimate (600-960%, dispels 2 buffs, +300 Gold) and Overdrive (600-960% per wave in an extra-large area; 300 Gold: 2nd wave and each wave dispels 1 buff; 600: 3rd wave and all allies guaranteed crits 5 s; 900: his Overdrive costs 0) detonate the bombs. A detonation deals 600-960% ATK + 40% of the target's current HP (capped at 800% ATK) in a medium area, and -30% Healing Received for 8 s, stacking 3 times; talent: detonation damage ignores 40% PDef beyond the usual 40% cap (up to 80%). Secret: cleanse + 4 s control immunity + 20-38% Max HP shield when controlled.

**D'Artagnan** (hero 5610, archer, Otherworld / Arcane Wisdom, quality 6 = SSR+; `Heroes.ShowTime` 2026-09-10; dtwiki `is_global` false, no release date, none found on 2026-12-06). Battle skills 56100 (basics), 56102 (Overdrive, UltraSkill 56102001), 56103 (Ultimate), 56104 / 56105 (secret / special), talents 56101 / 561011 / 561012 / 561013 (star 1 / 9 / 12 / 19).
- Matches the live text: Explosive Shells (ASkill 56103001, cd 10 s, first cast 3 s) `S.P_61*(8.0+(Lv-1)*0.7)` = 800-1220% ATK, ricochets once, x `(1 + 0.5 x Deathrattle stacks)` once talent L2 (buff 561011201, star 9) is on. Hail of Bullets (ASkill 56102001, cost 4, cd 22 s, first 8 s) 5 waves of 66-108% (`0.66+(Lv-1)*0.07`, Overdrive formula 7); talent L4 (buff 561012201, star 12) lowers its cost by her Awakening stacks (prop 80 `USkillExtraPower` -= `Buff_N_107`). Royal Gunpowder (PSkill 56105001): when an ally consumes Awakening, that ally gets +22% Crit Damage (prop 607, +2 per level) for 4 s, stacking 5.
- Talent L7 (BuffFactor 561013301, star 19): Damage Reduction (prop 901) `= 0.5 x (150 + cHurt 603 + cHurt_Other 607)`. The constant 150 is the base crit multiplier, so she has at least 75 Damage Reduction points with no Crit Damage at all, plus half her Crit Damage %. That lands in the same 901 pool as other Damage Reduction and enters the attacker's bonus factor (`x = S.801 + S.804 - T.901 - T.904`), so against an attacker with +50 Bonus Damage she alone turns x from about +50 into about -25 or lower.
- **Differs from the live text (talent L1 Precision Mark).** Data (PSkills 56101001-56101004): her Ultimate / Overdrive hits (skill types 2 and 3) add a Bullet Mark (buff 56101201, 3 stacks): -300 Crit Resist (prop 606 `aCrit_Other`) per stack, so -900 at 3 stacks = +60% crit chance for every ally hitting that target; at 2 and 3 stacks also true damage 2% / 4% of current HP (caps 50% / 100% ATK), and 6% (cap 150%) when the mark is consumed. dtwiki (2026-12-06): 3 stacks are removed for -30-48% Physical Defense for 4 s; no Crit Resist or %HP damage. The simulator runs the data version; not added to `overrides/` because it is a different mechanic, not a number.

**Poseidon**: Ice Age has no stun; it's 21 knockback pushes (120 ms each) whose spacing scales with AS in frame steps (120 / 80 / 40 ms at below +25% / +25-150% / +150% AS), plus 6 damage ticks and a 10 s -15% healing received debuff.

## Subclasses (checked in data)

- **Scout** (50202): +11% ATK (job), +65-83% AS (`attribute`), and -30 Bonus Damage on the unit's own basic-attack-type hits (event 6, attacker side). For Kurumi that includes every Zayin.
- **Sharpshooter** (50304): +8% ATK, +16% AS; every 5 basic-attack-type casts (event 16, skill types 1 and 4; Zayins count), the next one gets +1,500 Crit and +90-144% Crit Damage.
- **Lord** (40304): counts category-2 buffs, adds `count x (0.30 + 0.01 x (Lv-1))` to Bonus Damage on Overdrive hits (100x smaller than the description), then dispels categories 2 and 5 at skill end.
- **Arcane Duelist** (40201): +10.5% ATK per category-2 buff, max 4.
- **Sword Master** (40305): -2.7% defense per basic/skill on the current target, 10 stacks, primary target only.
- **Champion** (40204): extra 44% ATK hit on each damage event per target.
- **Swordsman** (40102): +6-10% defense ignore (inside the 40% cap).

## Wyrmspells (checked in data)

- Breach auras (e.g. Agility Aura) are a `BuffHalo` of radius 25 created at battle start: permanently active.
- Wild Advance: +170% AS (UR) while in Wild. Holy Light Shield Bash: on entering Grace, +60% Crit Damage (SSR) for 10 s (buff allows 3 stacks). Radiant Smite: on entering Grace, next Overdrive +162% Overdrive Damage Boost (UR). Rallying Roar: when Dragonmight lands on a unit with Morale, +112% ATK (UR) for 6 s.
- Dragonmight is the wyrm's skill (cd 15 s, start 6 s). The model's "Fervor to allies" Dragonmight is the gold (Sanctum Glory) wyrm. Wyrms are `Myths` 83xx (juvenile), 84xx (growth), 85xx (final): xx01 red, xx02 green, xx03 blue, xx04 light/gold, xx05 bone, xx06 black (from the animation names, e.g. `lead_dragon_blue03_skill_04_01`). Wyrm skill costs: blue and gold 2, red/green/black 3, bone 4.
- Blue wyrm (Arcane Wisdom; Nymph = `85031`): 3 orbs at 200/270/480 ms, each to 1 random ally (select 42, filter 21), each Overdrive cooldown -1 s (action type 11 "3 1"); enemy orbs `S.P_61*(5.8+(Lv-13)*0.15)`. It does **not** change Overdrive cost (no prop 80 effect anywhere in the blue wyrm kits). Black wyrm (`8x06` talents) adds buff 121 (+1 next cost) to enemies.
- dtwiki lists an `exclusive_faction` per wyrmspell: Radiant Smite, Rallying Roar, Holy Light Shield Bash = sanctum_glory; Efficiency Mastery, Aether Roar, Blessed Roar, Arcane Legacy = arcane_wisdom; Costly Bane = illusion_veil; Wild Advance = wild_spirit. Loadout rules aren't in the battle data; the user confirmed wyrmspells are faction-locked (a wyrmspell needs its faction's wyrm).
- Efficiency Mastery (`804066`, UR 135): on an Overdrive cast (event 16) by the wyrm or an ally whose `P_80` (USkillExtraPower, Overdrive cost modifier) is below 0, the caster gets +135 Overdrive Damage Boost (prop 810) until that skill ends.
- Arcane Legacy (`804245`, max SSR 102): any ally's Overdrive gives **that ally** 3 stacks; damage with source skill type Ultimate (2) or Special (5) gets +102 Bonus Damage while stacks remain; each Ultimate/Special skill end uses a stack. Enhanced Basic Attacks and Zayins count as basic attacks, so for Tohka it only boosts the Twin Slash hit, and her barrier cast wastes a stack.
- Aether Roar (`803186`, UR 56): at the end of the wyrm skill (event 17), +56% PDef to all allies and +56% ATK (prop 120) for 6 s to allies passing condition `803181202` = `T.P_79<=2` (prop 79 = current Overdrive cost = base cost + prop 80). Tohka's base cost is 3, so this is the same test as Efficiency Mastery: prop 80 below 0.
- Blessed Roar (`803245`, max SSR 66): every ally Overdrive moves a marker to that ally; on Dragonmight, the marked ally (last to Overdrive) gets a shield of 66% Max HP and Overdrive cooldown -3 s (action type 11).
- **Master auras and inlays** (checked in data and engine, 2026-12-06). Master Damage Boost Aura (`80199`, Breach = attack aura) and Master Damage Reduction Aura (`80299`, Refuge = defense aura) exist only at quality 9 ("UR+"); dtwiki: "Master Magic can only be inlaid, not equipped", so they only go in a sub-slot of the same type's aura (Agility Aura for Boost; Reflect / Drain for Reduction). The engine itself doesn't check slot type or position. Equipped they'd give +100 Bonus Damage (prop 801) / Damage Reduction (prop 901) to all allies (`60+(Lv-1)*8`, star level 6); inlaid (child skills `801998` / `802998`) `(60+(Lv-1)*8) x 0.25 x (1 + P998 + Effect)`. Effect = the inheritance bonus from wyrmspell relation tracks 201 (Reduction) / 202 (Boost), `MythMagicRelationTask` <relation>*1000 + step, `SocketEffectUp` 0.10 + 0.05 per step (1-37). Prop 998 `MM_InlayParam` (every inlaid aura's multiplier) is +0.2 from one UR howlkin (Demon `819010`). Read off the units in battle (30M tier, which owns that howlkin): +32.5 each at step 1, +77.5 at step 37. They land in the same pools as everything else: Boost in 801 next to Bonus Damage from skills, gear and subclasses; Reduction in 901, which subtracts from the enemy's 801 + 804 in the bonus factor. With both teams running both, each side's gain is cancelled by the other's Reduction, so the net effect is relative to teams without them and on damage that skips the bonus factor (true damage, reflect).
- The relation tracks also give ATK% / HP% (pools 110 / 310: 201 / 202 +5 to +50, x a multiplier task 1.4-4.0; 101 / 102 +3 to +30). The max preset sets every track to its top step; at 30M that is about +13-15% HP (and ATK) over step 1.
- Bug fixed 2026-12-06: the tiers' "UR" wyrmspell quality (8) made the engine read `Skill[7]` / `ChildSkill[7]`, which is 0 for the quality-9-only Master auras, so they did nothing equipped or inlaid. `applyAccount` now uses each spell's best own quality at or below the setting (or its lowest).

## Gear sets relevant to damage

Set bonuses are `EquipmentsExSkill` rows with `Type 0` (`Attribute` "prop_value" pairs, optional `SuitSkill`). Penetration (Last Whisper, weapon): +20% ATK, 12% defense ignore (inside the 40% cap). Judgment (Eagle Warrior Portrait, accessory): +12 Haste, +20 Overdrive Damage Boost. Arcane (2 pc, set 303, skill `70303`) is a **weapon + accessory** set, so it replaces Last Whisper and the Eagle Warrior Portrait: +15% HP and, 67 ms after spawn, a permanent -1 to prop 80 (a Prop_Export, not a buff, so it can't be dispelled or consumed). Crit Damage: +18% per 2 pieces. Haste: +10 per 2 pieces.

## Overdrive cost (checked in data and engine)

- Base cost is the ultimate's `ASkill.cost` (Tohka `46142001` = 3, Kurumi `56112001` = 3; cost_type 12). Prop 80 `USkillExtraPower` is added to it; prop 79 `USkillCostPower` = base + prop 80. If base + prop 80 <= 0 the Overdrive is free (`CouldRelease`).
- Efficiency Mastery and Aether Roar both need prop 80 below 0 at that moment. Costly Bane (enemy wyrmspell, illusion_veil) punishes prop 80 above 0 (UR: -100 Overdrive Damage Boost).
- Generic "next Overdrive" buffs: buff 102 = cost -1 per layer (BF 102 `80;-1`, tag 108, up to 10 layers); buff 121 = cost +1 per layer (BF 105 `80;1`, tag 102, up to 10). Both are hidden (category 1), permanent until used, and not dispellable. Each carries a portable skill (BF type 8): `1031`/`1032` fire on the holder's Overdrive cast (event 16) and destroy every buff with tag 102 / 108 (action type 26). So all + and - layers are spent together on the next Overdrive and net against each other and against permanent sources like the Arcane set.
- Buff 121 (+1) sources: black wyrm talents (`83061`/`84061`/`85061`), Caesar, Pinocchio, Artemis, Saad, Gaia, Hermes, Poseidon, Crassus, Morgana, Andvari, Cerberus, Pompey, Kurumi, the Lilith relic. Different tags: Hypnos Ultimate (+1 for 2.5 s, tag 1), Atanith talent (+1/+2, tag 25011201).
- Immunity to tag 102 (BuffFactor type 15 = ImmuneBuffWithTag): Hera (`57034`, permanent for allies sharing a faction with her: filter 40 `CampSameNum_S_T>=1`), Hercules (`470311`, himself at 11 stacks of his talent buff; each time he gains a stack he also removes buff 121 from the 1 ally with the most layers), Hitomi (`461012`, while her link condition holds), Venus (talent, herself), each wyrm (itself). Tohka has none: her 1,000 SP immunity buff blocks control tags only (2,3,5,6,7,9,12,18,19,20,36,301).
- Cost -1 sources that reach allies: Scheherazade skill (`26015302`, 1 ally), Honoka Sunweb Barrier (`26102401`, allies it touches), Hypnos (same-faction allies in her circle). Tohka's own: talent L4 (+1 layer of buff 102 per Twin Slash at >= 800 SP) and talent L7 (`46141207`, -99 for 6 s, the fatal-damage reset).

## Kurumi's supports (checked in data unless noted)

- **Lilith** (hero 3608), talent L7 (`360813001`): event 6, attacker in Wild (`P1.Buff_T_103==1`, tag 103 = Wild) and source `D4==9||D4==12` (the same test her Echo damage uses for "basic attacks or active skills") -> +50 prop 801 for that damage calc (action 28). The data has **no** check for Echo of Pain on the target; the live text requires it. Echo (`36081201`, 8 s, no stack) comes from her skill hits at 50% + 3% per 10% healing-received reduction.
- **Chiron** (hero 2503), talent `250313`: at battle start the highest-ATK ally (select 46) gets buff `250312201` carrying portable skill `25031002`: on each of that ally's casts at an enemy, 500 ms later an arrow for `S.P_61*(0.9+(Lv-1)*0.1)` (170% at max) of the holder's own ATK, credited to the holder; plus BuffTrigger +25 AS while in Wild (tag 103). Hero Mentor (`25034`): +25 AS to allies while they're in Wild.
- **Artemis** (hero 5702), live text: Overdrive gives ranged allies +25 Haste and +25-52% Bonus Damage for 6 s (talent L4: effects +50% duration). Phantom Hunt: each darkmoon enter/exit fires at every enemy Luminary, 50% Physical Defense Down (-35%, 8 s). Darkmoon = untargetable.
- Damage-source codes on events: `D4==9` / `D4==12` are the skill-hit / projectile sources (also used by Lilith's Echo damage), `D4==10` is excluded by Scout's penalty and other "direct hit" passives (likely buff/DoT damage). Not fully mapped.

## Tohka's supports (checked in data)

- **Xuan Wu** (hero 1607), Dance of Duality (`16074`): loops every 8 s over **all** allies with a shield (condition 190, `T.Buff_T_101>=1`, tag 101 = shield): gives Fervor (`2004`) to those with only Morale, Morale (`2002`) to those with only Fervor, and a random one to those with neither or both (action 43). The wiki text says one shielded ally. Morale in the data: +15 ATK% and +15 DR; Fervor: +15 PDef/MDef and +15 Bonus Damage, 8 s. Mystic Sun (talent) counts as a category-2 buff for Arcane Duelist / Lord.
- **Scheherazade** (hero 2601), Blessed Boon (`26015`, cd 24-16 s): next Overdrive cost -1 (buff 102) on herself and 1 ally chosen by highest current Overdrive cost (select `26015001`). Wish Fulfillment can repeat skill effects 2-3 times.

## Team energy (checked in engine and data)

- Overdrives (cost_type 12) spend shared team energy (prop 12 TeamPower = the team entity's prop 8). Max = `CopyModel.TeamPower` = 20 in every mode; start = `CopyModel.InitialTeamPower` (0) + attr 991 `GPR_Init`, which the battle setup fills from the wyrm's `Myths.PprMax`: blue 5, gold 2, green 3, black 3.
- Regen (`TeamPowerSpeedSystem`): `Common_TeamPowerRecover_Hero` = [0.43, 0.462, 0.494, 0.526, 0.558, 0.59, 0.623] per second, indexed by live heroes (6 -> 0.623), plus the team's prop 11 (attr 992 `GPR_Speed`, and Prop_Export to prop 15 `TeamPowerRecoverSpeed`). Blue wyrm opening (`83031201`): prop 15 +0.1 in the data (dtwiki: +0.15). Losing heroes lowers regen.
- Release check: energy >= cost + prop 80 (or cost + prop 80 <= 0), own cooldown, and the team public cooldown: no ally Overdrive within the last `team_cd` ms (Tohka 1,120, Kurumi 1,000; capped at 3,000).
- At 0.62/s and cost 3, a 6-hero team affords about one Overdrive per 5 s, far fewer than cooldowns allow (~0.5/s). Overdrives are energy-limited, so cost cuts matter more than cooldown cuts. Wyrm skills use the wyrm's own energy (cost_type 8), not team energy.

## Overdrive auto order, energy subclasses, Night Tale Lamp (checked in engine and data)

- Auto Overdrive AI (`NormalPlayerAutoKit`): live heroes sorted by `autoUSkillOrder` (the per-hero Overdrive order set in the simulator). Walks the list; a hero whose Overdrive can't be released (cooldown, energy, team public cooldown) is skipped without saving energy for it. Free Overdrives (cost + prop 80 <= 0) fire as soon as the hero can act. Energy is only reserved for a higher-priority hero that could release but is busy (CC / casting).
- High Priest (subclass `20301`): battle start +1 team energy (100 ms), then +1 every 9.5 s at level 1 down to 6.8 s at level 10 (buff `20301301` loops). Energy Recovery subclasses don't stack.
- Executor (`20303`, priest): at battle start the enemy team's regen (prop 15) -(0.35 + 0.02 x (Lv-1)) for **8 s only** (buff `20303301`), i.e. 2.8-4.2 energy total. "Executioner" (`30303`, assassin) is the kill-stacking ATK / Crit Damage subclass, unrelated to energy.
- Night Tale Lamp (Scheherazade NP `855128`, 6 ranks; BattleLogic per rank `[rank, wish, boon, peerless]`): rank 6 = `260193` / `260195` / `260198`. Peerless `260198`: at battle start every ally gets BuffTriggers +35 prop 810 (Overdrive Damage Boost) and +35 prop 722 (shield efficiency) per Morale and per Fervor held. Rank 6 Wish Granted: Morale + Fervor chance 45%. Rank 6 Blessed Boon: also targets the highest-ATK ally (not herself), +35% Max HP shield 8 s.

## Max HP formula (checked in engine, formula `1001001` via AttrFormula 1002, and `_GetHpMaxFinal`)

- Main_HPMAX (prop 1002) = [HP_Base(301) x StarMag(78) x HP_Role(304) x (1 + HP_Job(305)/100) x (1 + HP_Percent(302)/100) + HP_Other(303)] x (1 + HP_Percent2(310)/100) + HP_Other2(311) + HP_Other3(312) x StarMag / StarMag(const star); minimum 1.
- In battle: Max HP = Main_HPMAX x (1 + HP_SkillPercent(320)/100) + HP_SkillOther(321).
- Sources: gear-set and talent HP% (Arcane set `302_15`, Chiron `302_15`, etc.) go to 302; artifact treasure-part % lines (`310-1`) go to 310; Dreamcatcher (artifact 3607; Treasure BattleLogic entries are `Mastery` ids, here 36071-36078) adds 320 +15 to all heroes (MasteryFactor type 1) and 320 +15/+45 to wyrms (type 9). Many skill/relic HP effects also use 320 (361 BattleSkill.attribute entries).
- So Dreamcatcher's 15% stacks additively with other 320 sources and multiplies with gear/set/talent HP% (302) and treasure HP% (310).
- Other prop 320 sources (max values): artifact Blessings (Mastery 30101: +4.6% +0.6/level, heroes and wyrm; 30201/30203/30205: +2.4% +0.4/level), the Acolyte subclass (+2%), and heroes' own "In battle, increases HP" passives via `BattleSkill.attribute` (self only): Azure Dragon 30, Anubis 29, Dvalin 26, Siegfried 26, Hercules 24, Ophelia 20, Chiron 18, Helveil 18, Pompey 18, Crassus 10 (+10 ATK%), Hel 10 (+10 Haste), Spimo 10 (+4 AS). Plain "Increases HP by X%" talents and gear sets use 302 instead. Mode-only sources (expedition buffs, season themes, PvE scaling masteries 40001-40020) also use 320.

## Out-of-battle ATK% / HP% pools (checked in data and the simulator's attr builder)

- Main_ATK uses the same layout as Main_HPMAX: [base x StarMag x role x (1 + ATK_Job 105) x (1 + ATK_Percent 102) + flat 103] x (1 + ATK_Percent2 110) + flat 111/112; in battle x (1 + ATK_SkillPercent 120) + 121.
- Pool 102 (ATK%) / 302 (HP%): gear substat lines (6% each), gear gems (`EquipmentsGemValue` -> `EquipmentsExSkill` 102xxxxxx / 302xxxxxx, up to 36% each), set bonuses (Penetration 102 +20, ATK set +10, Arcane 302 +15, HP sets +10/+20), talents worded "Increases Attack/HP by X%" (Tohka 102 +10, Kurumi 102 +15), and the team artifacts Wings of Icarus (3202: 102 +3 -> +14 at level 20) and Sisyphus Monolith (3201: 302 +3 -> +14), Mastery 3202x / 3201x, MasteryFactor type 1 (all allied heroes).
- Noble Phantasm / relic base stats (engine `propertyAttrs`, table `Property.BasicAttr`, triplets prop / base / per level, x `PropertyStar.StarMag`): added out of battle with gear, as flat ATK_Other 103, HP_Other 303, Armor_Other 403, SPR_Other 503. So they sit after the first % pool (102 / 302: gear lines, sets, talents) and are multiplied by the second one (110 / 310) and by in-battle % (120 / 320). `ProtectAttr` is a half-size copy used by a flag in the same function (another mode; not traced). Checked 2026-12-06 on Star Crystal Bow 855003 (ATK 5,944 + 79.2 per level), Greatsword 855001, Flask 855141, Night Tale Lamp 855128.
- Separate multipliers: subclass bonuses (105 / 305 via HeroJob.TransferAttr), howlkin / artifact-part / oath % (110 / 310), in-battle buffs (120 / 320: Morale, Rallying Roar, Spiritual Power, Dreamcatcher, "In battle, increases HP" passives).

## Crit pools (checked in engine `SumCrit`/`SumaCrit` and the `Prop` table)

- Crit used in the crit-chance formula = SumCrit (prop 66) = min(Crit A 601, 1500) + Crit B 605. Crit Resist = SumaCrit (67) = min(602, 1500) + 606. Prop descriptions: 601 "暴击值A", 605 "暴击值B". Crit Damage A (603) is capped at 150.
- Pool A (601/602): account and gear sources (gear Crit / Crit Resist lines, artifacts such as Eye of Horus). Pool B (605/606): in-battle buffs and debuffs (e.g. buff factor 200501 +750, UA 34022201 +1200), uncapped.
- Star Crystal Bow (relic 855003, `Property.BattleLogic` ranks 1-6 -> BattleSkill 97031-97036): `attribute` 605_400 at rank 1 up to 605_750 at rank 6, i.e. Crit **B**, which sits on top of the 1,500 cap on pool A. +400 = +26.7 points of crit chance unless she is already at 100%. Test (2026-12-06, 30M, Green Kurumi, 24 battles each): bow -0.50 vs Star Crystal Greatsword -0.60 (noise about ±0.13), Kurumi 306M vs 295M damage per fight: a small edge, not a big one. All 12 generic relics on Kurumi (no own NP): Star Crystal Greathammer and Bow come out about +0.1 margin and +3-10% damage over the Greatsword over 72 battles each (Greathammer 311M, Bow 292M, Greatsword 283M per fight), about 1 standard error; the other nine are within noise.
- Eye of Horus (3501, Mastery 3501x, all allied heroes): Crit A +150 -> +300 and Crit Resist A 0 -> +150 at level 20. Flat points: +300 = +20% crit chance unless pool A reaches 1,500, crit chance is already 100%, or the enemy's resist exceeds your crit.

- Pool A caps (`Prop.Limit`): 1,500 for Crit 601, Crit Resist 602, Dodge 611, Accuracy 612, Block 621, Break 622; 150 for Crit Damage 603. The B props (605, 606, 624, 625) have no cap. A gear line that lands in a capped pool A does nothing.
- Where 30M accounts sit (`sim/tiers.json` 30m, all 42 units of the 7 meta teams, read from the engine at battle start, 2026-12-06): Crit A is at the 1,500 cap on every unit. Crit Resist A and Block A are at 1,500 on tanks, healers and supports (Gaia, Hypnos, Xuan Wu, Galahad, Prometheus, Chiron, Spimo, Venus, Ophelia, Scheherazade, Vivian, Morgana) and on some fighters' Block (Tohka, Hitomi, Saad, Azure Dragon, Asmodeus); damage dealers sit at 690-720 Crit Resist (Asmodeus 990) and 30 Block. Break: 30 (tanks/supports, Urd, Lilith), 894 (most ranged and assassin damage dealers), 1,500 (Tohka, Hitomi, Saad, Azure Dragon, Asmodeus). Flat Penetration (prop 64) is 113,261 on every unit (account systems). DefenseRate (prop 28) is 127.5 at 30M, so the defense floor K = 125 x 127.5 = 15,937, tiny next to 0.5-1.9M Armor.

## Flame of Olympus "Legacy" (artifact 3605, checked in data)

- Holder: highest-ATK ally in formation slots 3-5 (select 76051101, filter 5801 `T.P_37` = FormatePosIndex 3/4/5), any class. Level 20 skill `76058` gives it PSkill `760541001`.
- Trigger: BuffAdd (event 25) on **another** ally (trigger relation 2), where the buff's source is the holder (`P2==S`) and the buff category is 2 (buff) or 5 (stat buff) (`D4==2||D4==5`; for event 25, D2 = buff tag, D4 = buff category). Self-buffs and hidden (category 1) buffs don't trigger it.
- Effect (after the level 17 replacement): flat in-battle ATK (prop 121) = min(holder ATK x 0.48, target ATK) if the buff is a blessing (tag 14 Morale / 21 Fervor), otherwise x 0.42; 8 s, doesn't stack. Level 20 also casts Morale on all allies at battle start (which triggers it).
- Artemis as holder gives nothing to others in the data: her ally buffs (Overdrive Haste/Bonus Damage `57022304`, Darkmoon `57022300/301`, `570212201/202`) are all category 1; her only category-2 buff (Moon Soul ATK) is on herself.
- Azure Dragon (hero 4607) as holder: her shields (`46073302`, `46075301/302`, `460711201`, tag 101) are category 1, so applying them doesn't trigger Legacy. With talent L7 (flag buff `460713201`), when one of her shields on another ally is **broken** (event 26, `D5==2`), she gives the bearer Physical Defense Up (buff 209, category 5, PDef +35% 8 s): that triggers Legacy at the 42% rate. Deathrattle stacks (buff 119) are category 1 and don't.

## Damage reflect and lifesteal (checked in engine `Action_Prop_Export_HP.u__VampireAndInjury` and data)

- Reflect Aura (80209): a `BuffHalo` around each ally gives prop 711 Reflect_Percent +20 + 0.5 x (Lv-1) and prop 701 BeHeal_Percent (healing received) +30 + (Lv-1). Drain Aura (80208): prop 713 Leech_Percent +20 + 0.5 x (Lv-1) and prop 613 Doge_Other (flat Dodge) +300 + 10 x (Lv-1). Lv = the wyrmspell's star `SkillLevel`: UR uses the quality-5 star rows, so Lv 5 at most: Reflect 22% / +34% healing received, Drain 22% leech / +340 Dodge. In a sub-slot: x0.25 x (1 + prop 998).
- After every damage action (Prop_Export to HP, both export action classes), the engine sums the HP the target actually lost from that action (after shields and damage share, via `BuffCallBack`), D, and computes `u = D x (attacker Leech% - target Reflect%) / 100 + (attacker Leech_Other 714 - target Reflect_Other 712)`. Leech% and Reflect% are floored at 0.
  - u > 0: the attacker heals min(D, u) x (1 + attacker healing received % / 100) + flat healing received.
  - u < 0: the attacker loses |u| HP, at most D, as a direct HP export flagged as reflect. It skips the damage formula: no defense, damage reduction, PvP factors, crit or dodge on the attacker's side, though the attacker's shields / damage share can still absorb it (it passes `BuffCallBack`).
- Lifesteal and reflect net against each other: a 22% Drain attacker hitting a 22% Reflect target gets neither.
- Not included: heals (damage type 4), self-damage (attacker = target), and damage whose source entity is a buff (entity type 4: damage-over-time ticks and other buff-driven damage). Physical, magic, Overdrive, type 3 and true damage (type 6) all count; true damage is reflected in full, because D is the HP actually lost.
- Reflect is based on damage dealt per target, so area hits are reflected once per target hit. Example (30M, Light Zeus vs Otherworld, 1 seed): without Reflect Zeus dealt 1.43B and took 0 damage; with Reflect on Otherworld he dealt 454M, took 87M (his HP is 20M) and died at 21 s.

## Simulator input facts (checked while building sim/)

- The website's engine runs as a Web Worker: `{type:"init"}`, then `{type:"run", job, match, seeds, record, meter, maxFrames}` -> one `result` per seed (`win, ms, frames, timeUp, units, totals`). `maxFrames` defaults to 10,000 (400 s); 0 builds the battle without running it. Arena battles last 120 s.
- A side in an arena match: `{preset:"max"|"fresh", heroes:[...], wyrm:{id, star, level, spells, artifacts}, power, level, systems:{jobTrees, protagonist, atlas, relations, artifacts, friendship, towers, spells, howlkins, crown}}` (function `DS` in the engine chunk). Hero: `{id, pos, order, star, level, promotion, awake, awakeSkills, subJob, gear:[6 template ids], gems, relic:{id, rank, star, level}, odOff, topJob}`.
- `pos` is the 1-based FormateIndex (1-9); a hero at 0 is silently dropped. In battle the unit's formate is pos-1 (0-2 front, 3-5 middle, 6-8 back; 9 = wyrm).
- Artifact level = `TreasureList[].Grade` (0-20), compared against `Treasure.UnlockLogic` to pick the Mastery. The engine's max-account lists are shared between battles, so edits must clone them first.
- `result.win` is false at time-up even when the left side has more HP left; use HP margin or damage for time-up battles.
- The simulator's default build per hero (catalog `DF.heroes[].gear / subclass / relic`) is hideoutgacha's recommended build: gear set 1, first recommended subclass, first relic (usually the hero's own Noble Phantasm). Exceptions that own a Noble Phantasm but default to another relic: Mimir (own Flask of the Well of Wisdom `855141`, default Star Crystal Greatsword `855001`), Lilith (Embrace of Rebirth; default Star Crystal Greatsword), Loki (Horned Helm of Trickery; default Dwarven Musket), Catherine (Scepter of Deep Winter; default Dwarven Codex). The owner is `relic.owner` = hero id (`Heroes.ProperID` = the own NP). Until 2026-12-06 `sim/scenario.mjs` gave these four Divinity 1 instead of 3 at the 30m tier because it checked the equipped relic; fixed (owning an NP decides Divinity). Since then the simulator also equips the own NP by default (user: it is always best in slot), and naming only an NP id keeps the tier's rank / star (before, it fell back to star 7). Checked against the character pages for 30 meta units on 2026-12-06. Arachne and Kurumi have no build on the site; the defaults are the simulator's.
- Noble Phantasm effects are gated by the owner's progress (site text for Night Tale Lamp: Wish Granted at Purple 6, Blessed Boon at Red 6, the Peerless effect at Divinity 3). Divinity = hero `awake` (0-6); the max preset uses star 19 / Divinity 6, so all three parts are active.
- Wyrmspell slots by `type`: 1 attack aura, 2 defense aura, 3 roar, 4 special. Faction 0 = any wyrm; otherwise the wyrm's faction. Every wyrm's simulator default is Master Damage Boost Aura (80199) / Master Damage Reduction Aura (80299), both quality 9, plus its faction's roar and special.
- Faction ids: 101 elemental (red), 102 wild spirit (green), 103 arcane wisdom (blue), 104 sanctum glory (gold/light), 105 otherworld, 106 illusion veil (dark). Final wyrms 85xx: 8501 blazing (red), 8502 jade (green), 8503 nymph (blue), 8504 heavenglow (gold), 8505 nethercrypt (otherworld), 8506 shadowbane (dark).
- Rarity (`quality`) for account tiers. Artifacts (`Treasure`): 2 Sisyphus Monolith, Wings of Icarus; 3 Orpheus Lyre, Solomon's Ring, Sage's Stone, Sealed Magic Bottle; 4 Aladdin's Lamp, Golden Fleece, Sun God's Cloak; 5 (7 artifacts, e.g. Eye of Horus, Zeus's Thunder, Vajra); 6 (11, e.g. Flame of Olympus, Dreamcatcher, Holy Grail); 8 Mjolnir, The Elysian Cup; 9 Eternal Spear. Howlkins (`Demon`, 190): quality 3 x16, 4 x44, 5 x55, 6 x59, 8 x4, 9 x12; caps (`DemonQuality`): level 10, star 7 (q3/4/8) or 13 (q5/6/9), effect level 11.
- Team power (FightScore) is only an input in the simulator (`side.power`, default 10M split across heroes); the battle never reads it (team prop 41 appears in no formula). The game's power formula isn't in the battle data (only skill-score parts, the `SkillScoreB` columns), so performance-vs-power needs power figures from the game.
- The simulator's "arena" is copy 10 (`CopyModel` 10: battle_type 6, copy_time 6000 = 120 s), with no PvP-only rules (no `inforce_prop` stat changes, unlike copy 17).
- Wyrmspell sub-slots (engine `initMyth` / `magicSkill`): a `MagicsList` entry may carry `SlotMagicList` [{IKey, IValue: spell id}]; each held spell adds its `MythMagic.ChildSkill[quality-1]` (the reduced version) at the held spell's own star level. The max preset sets no sub-slots. Unequipped owned spells still add their star's `HeroAttrUp`; `RelationBattleList` tasks, `MythsTitle` and `MythsAttrLvList` add more team stats.
- Artifact footprints (dtwiki `columns` x `rows`; the battle data has none) are in `sim/artifacts.json`. The grid is 8x8, plus a 6x6 page near max. The simulator's default heavenglow list (10 artifacts, 68 cells, includes Golden Apple, which dtwiki marks not on global) does not fit 8x8 alone.
- Max-vs-max stalemates come from howlkins: with all 190 howlkins maxed on both sides, healing outruns damage (e.g. Spimo 46.6B healed in 120 s vs 11B total enemy damage) and fights time out; with howlkins off on both sides the same matchups end in 28-118 s. Other account systems change little; friendship and towers change nothing (2026-12-06, 2 seeds x 2 matchups).
- Howlkins in the simulator's arena (copy 10 -> `CopyType` 6, Type 1; engine `initDemons`): each howlkin adds its `FightAttr` and its effect (`DemonEffect` by EffectLevel, the in-game "+N", max 11); stars (`Demon.Attr` per star, props 806/906) only count in Type 2 copies, and `Level` is never read. So "howlkins off" removing the max-preset stalemate is about the 190 effects at +11.
- Oaths = the simulator's "relations" system: `NewRelation.PageList`, pages 11-16 = classes (Param 1-6), 21-26 = factions (Param 101-106). Page `Level` (1-100, `NewRelationLevel.AttrAdd` 0 -> 1.4), page score (`NewRelationClass` tiers by score range), promotions (`NewRelationPromote`, LevelMin 1-35). The page buff itself only applies in copy types 9/10 (`relationPage`), so in the arena oaths act through the class-tier buff and promotions.
- Hero level in the simulator: `level` (1-100, grade 0) and `promotion` by grade (I 1-100, II 101-250, III 251-450, IV 451-700; the in-game "IV 220" = promotion 670); `topJob` is the top tier (-1 = not unlocked). Star 7-12 = Purple 1-6, 13-18 = Red 1-6, 19 = Diamond. Divinity = `awake` (0-6).
- Stellar power (in-game name, user-confirmed numbers) = the wyrm title system (`MythsTitleId` + `MythsAttrLvList`, part of the simulator's "spells" account system): title level n gives flat ATK / HP / PDef / MDef (`MythsTitle.TotalAttrUp`, e.g. title 47: 5,568 / 55,675 / 5,568 / 5,568), plus three attribute tracks by level (`MythsTitleAttrLevel` types 1 ATK, 2 HP, 3 PDef+MDef; level 477: 11,415 / 114,150 / 11,415). A 30M account (title 47, track level 477) shows about 17,000 ATK / PDef / MDef and 170,000 HP.
- Dragon Crown (simulator) is probably the in-game "magical star chart": core level 1-100 gives ATK% and HP% (pools 110 / 310) +0.25 per level (25% at 100); each faction tier 1-50 gives ATK% / HP% +0.5 per tier (25% at 50) and PDef% / MDef% (16% at 50). The user sees about 25% ATK and 25% HP from each at 30M, i.e. maxed, so tiers keep the crown at max.
- Gear substat lines: the website builds each hero's `EquipsList` as `[{TemplateId}]` only, but the engine's hero parser also reads `EntryList: [{ValueId}]` per piece (ids from `EquipmentsExEntryValue`) and adds each line's stat. `sim/scenario.mjs` adds them through the account hook from a hero's `"lines"` field (spread round-robin over the pieces; the engine just sums them). Checked at 30M: +1 HP line +1.9-2.75% Max HP, +1 PDef / MDef line +4.0-5.6% Armor / Magic Resist, Crit Resist / Block lines +60 below the cap and nothing at 1,500.
- Reading unit stats: with `DT_EXPOSE_BATTLE=1`, `sim/engine_host.mjs` leaves the last battle in `globalThis.__dtBattle` and the fixed-point converter in `globalThis.__dtNum`; `__dtNum(b.GetE(uid).GetCompProp().GetProp__World_EnumProp(b, prop))` gives any prop (run with `maxFrames: 2` for start-of-battle values). `record: true` gives every hit (`timeline.events`, `k: "hit"`: src, tar, v, crit, blc, hit, dmgType).
- Cost: about 0.4 GB of memory per engine instance; one 120 s battle is 10-14 s of CPU (i7-13650HX or this workspace), less when a team is wiped early.
