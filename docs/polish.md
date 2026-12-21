# Polish pass

Deferred Minor findings.

## b001
- [ ] `cred_nds/000` - `Nintendo DS staff` - Lowercase `staff` matches the JP verbatim, whereas every other credit header (including `SNK PLAYMORE / Staff`) uses title case - `{nl}{nl}{nl}Nintendo DS Staff`
- [ ] `cred_nds/006` - `Original staff` - Same title-case mismatch with the rest of the credit headers - `{nl}{nl}{nl}Original Staff`
- [ ] `prof7/002`, `prof7/006`, `prof8/003`, `prof9/008` - `6月26日` / `7月6日` / `7月5日` - While 3-letter month abbreviations are needed for longer months (`Sep.`, `Nov.`, `Dec.`) to fit the 57 px profile box, four-letter `June` and `July` (like `May`) are normally left unabbreviated in standard English and fit comfortably in 57 px (keeping `Jun.`/`Jul.` for uniform 3-letter alignment is also acceptable) - `June 26`, `July 6`, `July 5`

## b002
- [ ] `tit7/010` - `居残り組のペアルック` ("the stay-behind group's matching outfits", Ash's ending where they stay back from the trip in matching clown outfits) - `"Matching Outfits, Left Behind"` reads ambiguously as forgotten clothes rather than students left behind wearing matching outfits. - `Left Behind in Matching Outfits`
- [ ] `ui/album/sound_prompt` - `聴きたいサウンドを選んでください。` ("Please choose the sound/track you want to listen to.") - `"Choose a sound to listen to."` reads slightly literally for a BGM player (though it mirrors the `Sound` mode label). - `Choose a track to listen to.`

## b004
- [ ] `7/EV000/0008` - `ドガァァッ！` (heavy impact/explosion sound) - Minor SFX spelling inconsistency: hyphenated `*Ka-boom!*` vs. glossary's unhyphenated `*Kaboom!*` (for `ドカーン`). - `*Kaboom!*` (or `*Crash!*`)
- [ ] `7/EV000/0041` - `ま～にゃ～。なんでもアタシ、日本中が注目する天才ゴールキーパーらしいからさぁ～` (Angel boasting casually about being a genius goalkeeper) - "It seems I'm..." sounds slightly stiff for Angel's breezy, teasing voice. - `Well, yeah, nya~. Apparently I'm a genius goalkeeper with all of Japan watching me, after all~`
- [ ] `7/EV000/0048` - `いって！　なぜ俺にチョップする` (player reacting after Angel chops him) - Progressive "Why are you chopping me?" sounds ongoing rather than reacting to a single chop. - `Ow! Why'd you chop me?`
- [ ] `7/EV000/0134` - `ザワザワ‥‥` (class murmuring) - Minor punctuation mismatch with `glossary.md` (`ざわざわ` -> `*Murmur, murmur...*`; context line `7/EV000/0145` also omits the comma). - `*Murmur, murmur...*`
- [ ] `7/EV000/0165` - `よう、{given}。ちょっと食堂でしゃべらねえ？` (Kyo inviting the player to talk in the cafeteria) - "Want to go hang out and talk" is a bit wordy and stiff for Kyo (`wanna` is allowed for him). - `Hey, {given}. Wanna chat in the cafeteria for a bit?`
- [ ] `7/EV000/0204` - `そうなのか‥‥` (player reacting casually to Angel's news about Leona) - "Is that so..." reads slightly formal for the player's flat, casual register with classmates. - `Really...?`

## b063
- [ ] `8/EV000/0019` - `貴様は飼い犬ではないだろう。他人に許しなど乞うな！` (you are no kept/tame dog; do not beg for forgiveness) - "house dog" is a stiff calque of `飼い犬` for Geese's grand register. - `You are no lapdog, are you? Do not beg others for forgiveness!`
- [ ] `8/EV000/0056` - `ええっ！？　それはまかりとおしてくださいよ～！` (please let today's tardiness slide) - Right after Andy threatens make-up lessons, "let that fly" reads slightly ambiguously as referring to the make-up lessons rather than today's tardiness. - `Whaaat!? C'mon, let this one fly, pleeease!`
- [ ] `8/EV000/0062` - `修学旅行のしおり作りを手伝ってほしいんだ。どうだい？` (help make the school trip booklets) - Glossary uses `trip booklet` for `しおり` (as in `0070` and `0079`); "school trip booklets" is tighter and more consistent than "booklets for the school trip". - `I'd like you to help me make the school trip booklets. What do you say?`
- [ ] `8/EV000/0066` - `だめですか？` (can't I? / is that not okay?) - "May I not?" is overly archaic and stiff for Mai's soft, pleading tone with Andy. - `Can't I?`
- [ ] `8/EV000/0138` - `決めつけないで。関わらないで。わたしには‥‥なにも、いらない` (do not make assumptions / jump to conclusions about me) - "Do not decide for me." softens the meaning of `決めつける` ("presume/assume" how she feels). - `Do not make assumptions. Do not get involved with me. I... do not need anything.`
- [ ] `8/EV000/0141` - `仕方ないよ。きっとミナ、転校してきたばかりで緊張してるんだと思う` (can't blame her; she just transferred and is probably nervous) - "It can't be helped." is a literal calque of `仕方ないよ` that feels stiff for Haruka. - `Can't really blame her. I bet Mina's just nervous, since she only just transferred here.`
- [ ] `8/EV000/0186` - `うん。捨てるのももったいないから。じゃあね` (yeah, it'd be a waste to throw out; see you) - "Yes." is a little stiff for Mai's casual `うん` to Junpei right before "See you!". - `Yeah. It'd be a waste to throw it out. See you!`
- [ ] `8/EV000/0190` - `とりあえず食べようぜ！　いただきまーす` (let's eat; dig in) - "Thanks for the food!" is a literal `いただきます` calque when Mai has already left and Junpei is digging in with Rock. - `Anyway, let's eat! Time to dig in!`

## b114
- [ ] `9/EV000/0055` - `ん、急に日陰が‥‥雲？` ("Hm, it suddenly got shady... A cloud?") - Minor repetition of "all" in `all shady all of a sudden`. - `Hm? It got shady all of a sudden... Is that a cloud?`
- [ ] `9/EV000/0124` - `‥‥欠席者はいないようだな。では朝礼を始める` ("...No one absent, it seems. Then let's begin morning homeroom.") - `朝礼` here is the classroom's morning homeroom/announcements rather than a school-wide `morning assembly`. - `...No one absent, it seems. Then we begin morning homeroom.`
- [ ] `9/EV000/0129` - `は‥‥はーいっ！` ("Y-Yeees!" / "C-Comiiing!") - Stretching the final consonant in `Cominggg!` looks awkward compared to stretching the vowel (consistent with Hatsushiro's `Sooo` style in `docs/style-reference.md`). - `C... Comiiing!` (or `H-Heeere!`)
- [ ] `9/EV000/0135` - `初代はビクトリー王国から転校してきた留学生だが、日本語は問題なく扱えるそうだ` ("Hatsushiro is an exchange student transferring from Victory Kingdom, and I am told she handles Japanese without issue.") - `her Japanese is no problem` reads slightly stiffly/calqued. - `Hatsushiro is an exchange student from Victory Kingdom. I am told she speaks Japanese without issue.`
- [ ] `9/EV000/0194` - `あれから麻宮、本当に誘われたらどうしようってオロオロしてたぞ。けっこう脈ありかもよ？` ("Since then Asamiya's been all flustered, wondering what to do if you really ask her. You might have a shot, y'know?") - `in a tizzy` sounds slightly fussy/old-fashioned for Kyo's casual jock voice. - `Asamiya's been all flustered ever since, wondering what to do if you really ask her. You might have a shot, y'know?`
