-- The story shelf: pick a cover, play that issue, come back to the shelf.
-- Copied into the game as data/story/shelf.lua by pulp-fight-story.py.
local titleFont, textFont = fontNew('PulpTitle.def'), fontNew('PulpText.def')
local rect, text = rectNew(), textImgNew()

local function box(x, y, w, h, c, dim)
	rectReset(rect)
	rectSetLocalcoord(rect, 1280, 720)
	rectSetWindow(rect, x, y, x + w, y + h)
	rectSetColor(rect, c[1] * dim, c[2] * dim, c[3] * dim)
	rectSetAlpha(rect, 255, 0)
	rectUpdate(rect)
	rectDraw(rect)
end

local function write(font, str, x, y, scale, c, dim)
	textImgReset(text)
	textImgSetLocalcoord(text, 1280, 720)
	textImgSetFont(text, font)
	textImgSetAlign(text, 0)
	textImgSetColor(text, c[1] * dim, c[2] * dim, c[3] * dim, 255)
	textImgSetScale(text, scale, scale)
	textImgSetPos(text, x, y)
	textImgSetText(text, str)
	textImgDraw(text)
end

-- One word per line keeps long headlines inside a cover
local function cover(issue, x, size, dim)
	local w, h = 340 * size, 480 * size
	local top = 345 - h / 2
	box(x - w / 2 - 6, top - 6, w + 12, h + 12, {255, 240, 215}, dim)
	box(x - w / 2, top, w, h, issue.colour, dim)
	write(titleFont, 'PULP FIGHT', x, top + 65 * size, 0.72 * size, {250, 210, 60}, dim)
	write(textFont, issue.number, x, top + 110 * size, 0.8 * size, {255, 240, 215}, dim)
	local y = top + 190 * size
	for word in issue.headline:gmatch('%S+') do
		write(titleFont, word, x, y, 0.55 * size, {255, 255, 255}, dim)
		y = y + 50 * size
	end
	write(textFont, issue.title, x, top + 450 * size, 0.9 * size, {255, 240, 215}, dim)
end

local function pick(issues, heading, help, at)
	local pos, ready = at, false
	while true do
		local keys = motif[main.group].menu
		local done = getInput(-1, keys.done.key)
		if esc() or getInput(-1, keys.cancel.key) then
			esc(false)
			return nil
		elseif not done then
			ready = true -- the key that opened the shelf must be let go first
		elseif ready then
			if keys.done.snd then sndPlay(motif.Snd, keys.done.snd[1], keys.done.snd[2]) else sndPlay(motif.Snd, 100, 1) end
			return at
		end
		local step = getInput(-1, motif.option_info.menu.add.key) and 1 or getInput(-1, motif.option_info.menu.subtract.key) and -1 or 0
		if step ~= 0 and issues[at + step] then
			at = at + step
			sndPlay(motif.Snd, motif[main.group].cursor.move.snd[1], motif[main.group].cursor.move.snd[2])
		end
		pos = pos + (at - pos) * 0.2
		clearColor(28, 24, 22)
		write(titleFont, heading, 640, 70, 0.7, {255, 240, 215}, 1)
		for i, issue in ipairs(issues) do
			if i ~= at then cover(issue, 640 + (i - pos) * 390, 0.8, 0.4) end
		end
		cover(issues[at], 640 + (at - pos) * 390, 1, 1)
		write(textFont, help, 640, 680, 0.7, {200, 185, 165}, 1)
		refresh()
	end
end

local function play(issue)
	local page = 'data/story/' .. issue.mode .. '-'
	setGameMode(issue.mode)
	setMatchNo(1)
	launchStoryboard(page .. 'cover.def')
	while true do
		local ok = launchFight{
			p1char = {issue.p1}, p1pal = 1, p1numchars = 1, p1teammode = 'single', p1rounds = 1,
			p2char = {issue.p2}, p2pal = 1, p2numchars = 1, p2teammode = 'single', p2rounds = 1,
			stage = issue.stage, music = issue.music, ai = issue.ai,
			continue = false, vsscreen = false, victoryscreen = false, winscreen = false,
		}
		if not ok then return end
		if getWinnerTeam() == 1 then
			if issue.film then launchStoryboard(issue.film) end
			launchStoryboard(page .. 'win.def')
			return
		end
		launchStoryboard(page .. 'lose.def')
	end
end

return function(issues, heading, help)
	local shelfMode, at = gameMode(), 1
	while true do
		at = pick(issues, heading, help, at)
		if at == nil then break end
		play(issues[at])
		esc(false)
		start.exit = false
		setGameMode(shelfMode)
		playBgm({source = 'motif.title', interrupt = true})
	end
	setMatchNo(-1)
end
