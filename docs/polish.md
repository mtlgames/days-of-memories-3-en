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

## b003

## b005
- [ ] `7/EV000/0258` - `それに{given}くんだって、ちゃんと手伝いにきてくれたじゃない` (Athena, saying he actually came to help) - Slight addition: "like you promised" is not in the Japanese (`ちゃんと` = properly/actually) and clashes slightly with his reply in `0259` that he is only there for committee duty. - `Besides, you actually came to help out, didn't you, {given}-kun?`
- [ ] `7/EV000/0264` - `いいのいいのっ！　お祭りごと大好き！！` (Misato, cheerfully insisting she wants to help) - "Sure I'm sure!" reads clunkily in English. - `Of course, of course! I love big events!!`
- [ ] `7/EV000/0296` - `クーラちゃん！　今ウィップ先生の話してたの！　先生の女優姿、見てみたいよね～はうう！` (Misato, excited about seeing Whip as an actress) - Uses "wanna", which the glossary restricts to the casual-speaker list (Haruka is listed, not Misato, and this is the real Misato before the swap); `~?` is also awkward punctuation. - `Kula-chan! We were talking about Whip-sensei! Don't you want to see her as an actress? Hauh!`
- [ ] `7/EV000/0323` - `断る` (PLAYER, bluntly turning down Ash's offer to help) - "No thanks." is softer than his deadpan `断る` and slightly undercuts Ash's wounded reaction in `0324`. - `I refuse.` (or `Pass.`)
- [ ] `7/EV001/0011` - `なによ、{given}まで！　{given}なんて、教科書持ってきても読まないくせに！` (Kula, snapping back at the player) - Repeating `{given}` at the end of two consecutive short sentences reads slightly stiff in English. - `Not you too, {given}! You don't even read your textbooks when you do bring them!`
- [ ] `7/EV002/0010` - `もー、少しは遠慮しなさいよ` (Athena, scolding him for immediately worrying about his share of her bento) - `遠慮` here refers to modesty/restraint rather than holding back. - `Geez, show a little restraint!`

## b007
- [ ] `7/EV008/0006` - `私もクーラちゃんみたいなモデル体型になりたいよおおっ！` (I want a model's figure like Kula-chan's too!) - Uses `wanna`, which the glossary restricts to the casual-speaker list (Haruka is listed, real Misato is not; in EV008 this is the real Misato). - `I want a model's figure tooooo, just like you, Kula-chan!`
- [ ] `7/EV008/0010` - `おおおおおおおお姫様だっこ‥‥！？` (P-p-p-princess carry...!?) - `Carry me like a princess` reads like a reaction to a direct offer, whereas Kula has only mentioned the concept in general (`0012` is when she asks the player to do it). - `C-C-C-C-Carried like a princess...!?`
- [ ] `7/EV008/0018` - `けけけけけけけけ結婚前にしちゃ‥‥` (Doing that before marriage is...) - Repeats `you can't` right before `7/EV008/0019` (`Y-You can't do thaaat!!!!!!!!`), breaking the two-line sentence flow. - `B-B-B-B-Before we're even married...`
- [ ] `7/EV008/0025` - `‥‥Ｋ´に教えてもらえ` (Have K' tell/explain it to you) - `teach you` is a slight calque of `教えて` for asking what a word means. - `...Ask K' to explain it to you.`
- [ ] `7/EV009/0022` - `{given}は、言ってもバカにするよ‥‥` (Even if I tell you, you'll just make fun of me, {given}...) - Third-person `her` creates a brief ambiguity with Angel, whom they are arguing about; Kula's style-reference allows `me`/`my` alongside `Kula`. - `If Kula told you, you'd just make fun of me, {given}...`
- [ ] `7/EV009/0024` - `‥‥いいもん。もう、アンヘルとは口きかないって決めたんだから` (Whatever/doesn't matter; I've already decided never to talk to Angel again) - `That's fine` sounds slightly off as a sulky brush-off after the player's question in `0023`. - `...Doesn't matter. Kula's already decided never to speak to Angel again.`
- [ ] `7/EV010/0030` - `ふうん。それも改善されるといいわね` (Hmm. I hope that improves too.) - Adds `on this trip`, which is not in the Japanese and appears before Whip brings up the school trip in `0035`. - `Hmm. I hope that gets better, too.`

## b009
- [ ] `7/EV018/0036` - `なんだよ、あいつ。俺は邪魔するつもりじゃ‥‥` ("What's with her? I didn't mean to get in the way...") - "I never meant she was in the way..." is awkward English and shifts the subject of `邪魔する` from Kyo to Misato. - `What's with her? I didn't mean to get in the way...` (or `What's with her? I didn't mean to make her feel in the way...`)
- [ ] `7/EV020/0043` - `ただしボイストレーニングしないと素人が急にやっても恥かくだけだぞ` ("Without voice training, jumping in as an amateur will only embarrass you") - Awkward shift from third-person "an amateur" to second-person "you'll only embarrass yourself". - `But if you jump in as an amateur without any voice training, you'll only embarrass yourself.`
- [ ] `7/EV020/0047` - `わ、わかったよ。{given}、そんな怖い顔するなって` ("O-Okay, okay, don't make such a scary face") - "I-I understand." sounds stiff for a flustered Ash backing down. - `A-All right, all right. {given}, don't make such a scary face.`
- [ ] `7/EV021/0015` - `{given}の分を作るくらいのチョコレートなら、まだ溶けているよ` ("Enough melted chocolate left to make a portion for you") - "your share" implies Aoi already has a share claimed; "a serving for you" is more natural. - `I still have enough melted chocolate to make a serving for you, {given}.`
- [ ] `7/EV021/0050` - `アッシュはいつも俺の想像のはるか斜め上をいくからな` ("Ash always goes way beyond my imagination in a bizarre direction") - "and off to the side" is a literal calque of `斜め上` that reads slightly awkwardly. - `You always go way over my head—and straight out into left field, Ash.`
- [ ] `7/EV021/0063` - `たしかに、そうね。私でもギリギリの攻防戦よ` ("Even for me, it's a close battle") - "a battle I'm barely holding" is slightly unidiomatic ("holding the line" or "winning"). - `That's certainly true. Even for me, it's a battle I'm barely holding the line in.`
- [ ] `7/EV022/0007` - `え！` (Athena startled by Ash's revealing outfit sketch) - "Oh!" is a bit mild for her startled reaction. - `Huh?!`
- [ ] `7/EV022/0014` - `う、これはまた‥‥` (Player taken aback by the sketch) - "Ugh," conveys disgust rather than being startled/speechless. - `Whoa, this is really...`
- [ ] `7/EV022/0018` - `ブリっ子よばわりするヤツラにも、麻宮アテナの激しさを見せつけるチャンスじゃないの！？` ("Isn't this your chance to show those who call you a goody-goody how fierce Athena Asamiya can be!?") - Rendered as a statement with `!`, slightly softening Ash's rhetorical `じゃないの！？`. - `Isn't this your chance to show even the ones who call you a goody-goody how fierce Athena Asamiya can be!?`
- [ ] Note on `7/EV022/0020`: the original JP mistakenly tags this line as `PLAYER` (`{spk:01}`), though the brackets (`「」`) and context show it is Ash speaking to `{given}`; the EN correctly translates it for Ash and preserves both `{given}` placeholders (consider noting `7/EV022/0020` in `glossary.md`'s wrong-speaker-tag list).

## b010
- [ ] `7/EV022/0032` - PLAYER: `俺のことはあきらめてくれ` ("Give up on me.") - `Please give up on me.` sounds slightly too polite/literal for PLAYER, who only uses polite register with Whip. - `You can give up on me.`
- [ ] `7/EV024/0005` - Kyo: `ふうん。で、なに探してんだ？` ("Huh. So, what are you looking for?") - `探してんだ` ("looking for", echoing `テーマ探し` in `0003`) is rendered as "looking at". - `Huh. So, what are you looking for?`
- [ ] `7/EV024/0039` - PLAYER: `工場じゃなくても、お土産もらえるところならあるが` ("Even if they aren't factories, there are places where you can get souvenirs.") - Singular "It's not a factory" clashes with plural "places". - `They aren't factories, but there are places that give you souvenirs.`
- [ ] `7/EV024/0048` - PLAYER: `（そんな究極の選択なのか）` ("Is it really that hard a choice?") - "that much of an ultimate choice" is a slightly stiff calque of `究極の選択`. - `(Is it really the ultimate dilemma?)`
- [ ] `7/EV026/0028` - PLAYER: `俺にもあまりかまうなよ。恥ずかしいから` ("Don't mess with / fuss over me so much either. It's embarrassing.") - "Don't bother with me" usually means "don't take the trouble to deal with me", slightly missing `かまう`. - `Don't mess with me so much either. It's embarrassing.`

## b011
- [ ] `7/EV027/0038` - `別に。出て行きにくかっただけだ` ("Not really. It was just awkward to step out.") - `walk out` suggests leaving a room or meeting rather than stepping out from where he was eavesdropping. - `Not really. It was just awkward to step out.`
- [ ] `7/EV028/0021` - `ちがうジャンルの音楽に触れれば、新曲のヒントにもなるんじゃないか？` ("Experiencing/trying a different genre of music might give us hints for a new song.") - `音楽に触れれば` refers to actually playing/trying her genre together, not just `hearing` it (he says in `0025` he has already heard her songs on TV). - `And trying a different genre might give us ideas for a new song, right?`
- [ ] `7/EV029/0000` - `ヤダ！　こんな服なら着ない！` ("No way! Not wearing clothes like these!") - `Not wearing it if it's clothes like these!` has an awkward singular `it` / plural `clothes` mismatch. - `No way! Not wearing clothes like these!`
- [ ] `7/EV030/0029` - `がんばれとは、言わないのね` ("You're not going to tell me to do my best.") - Simple present `You don't tell me to do my best.` reads like a stiff habitual statement rather than a reaction to what he just said (keeping within Leona's allowed contractions). - `You are not going to tell me to do my best.`
- [ ] `7/EV030/0034` - `大丈夫かな？　まあ、あとは気持ちの問題か` ("Will you be okay? Well, the rest is just a mental thing.") - `気持ちの問題` contrasts with her healed body as a mental hurdle; `up to how you feel` sounds more like mood or physical condition. - `Will you be okay? Well, I guess the rest is just a mental thing.`
- [ ] `7/EV031/0011` - `それに神鷺には、人の言うことを素直に信じる良さがあるし` ("Besides, one of your good points, Kamisagi, is how earnestly you take people at their word.") - `you've got a good side` mildly implies the rest of her is bad rather than praising a positive quality. - `And one of your good points, Kamisagi, is how you take people at their word.`
- [ ] `7/EV031/0012` - `もう、{surname}君ったら！　こうなったらなにかオゴっちゃうよ！` ("Geez, {surname}-kun! Now I've gotta treat you to something!") - `Geez, {surname}-kun, you!` is an awkward calque of `～君ったら`. - `Geez, {surname}-kun! Now I've gotta treat you to something!`
- [ ] `7/EV031/0014` - `りょーかいっ！　買ってくるから、ちょっと待っててね！` ("Rogeeer! I'll go buy it, so wait right here!") - `Rooger!` reads as "roo-ger" (rhyming with "cougar") instead of a drawn-out "Roger". - `Rogeeer! I'll go buy it, so wait right here!`
- [ ] `7/EV032/0010` - `なんでもゆーこと、聞いてもらうから♪` ("You've gotta do anything I say~") - Doubling `~♪` is slightly redundant and diverges from Game 7 Angel's style-reference note (`☆ and ♪ become "~"`). - `And then you gotta do anything I say~`

## b012
- [ ] `7/EV033/0028` - いいや。別に ("No, not really.") - Answers Whip's yes/no question about talking in her sleep ("Don't tell me I said something strange in my sleep?"); "No. It's nothing." fits awkwardly compared to the other style-reference gloss for 別に. - `No. Not really.`
- [ ] `7/EV033/0046` - はい ("Yes.") - Replying to Whip-sensei as she heads back to the staff room; "Okay." drops the plain-polite register Aoi uses with Whip. - `Yes, Sensei.` or `All right, Sensei.`
- [ ] `7/EV035/0011` - テキトーないいがかりつけてんじゃねぇぞ、てめぇ ("Don't go making up random accusations, you jerk!") - "accusing me of random crap" is slightly awkward, and "damn you!" sounds stiffer than Kyo's usual banter. - `Don't go making up random crap about me!`
- [ ] `7/EV036/0011` - キミの燃える魂をイメージして作ったのに…… ("And I made it with your burning soul in mind...") - "in the image of" is a slight calque of イメージ; "picturing" reads more naturally while still setting up K''s retort in `0012`. - `And I made it picturing your burning soul...`
- [ ] `7/EV037/0004` - 新曲の歌詞だ。いいイメージが浮かばなくて‥‥ ("Lyrics for a new song. I can't get a good idea/vibe...") - "It's lyrics" mismatches number and "a good image" is a slight calque of イメージ. - `Lyrics for a new song. I can't get the right vibe...`
- [ ] `7/EV039/0007` - ショー全体の雰囲気をこわさない、おとなしい服に作り直せといってきたのさ ("He told me to remake them into subdued clothes that won't spoil the mood of the show.") - "meek clothes" is an overly literal rendering of おとなしい for apparel. - `He told me to remake them into toned-down clothes that won't spoil the mood of the show.`
- [ ] `7/EV041/0000` - ‥‥今日はギターを持ってきたし、曲を作ろう ("...I brought my guitar today, so I'll write a song.") - "let's write a song" sounds slightly unnatural for Aoi talking to himself alone on the roof. - `...I brought my guitar today, so I'll write a song.`

## b013
- [ ] `7/EV042/0024` - `一緒に行くのが楽しみなんだが` ("I'm looking forward to going together, though.") - The trailing `, you know.` sounds a bit chatty/Athena-like for the protagonist's flat, understated voice (`なんだが` is a hesitant "though"). - `I'm looking forward to going together, though.`
- [ ] `7/EV042/0045` - `そうね。だから行くって伝えてある` ("True. That is why I told her I'm going.") - Uses `That's`, which falls outside Leona's allowed contractions (`I'm / don't / it's` only per style reference). - `True. That is why I told her I'm going.`
- [ ] `7/EV042/0047` - `本当はまだ迷っていたけれど‥‥` ("Truthfully, I was still unsure, but...") - Opening with `Really,` reads like a conversational filler rather than Leona's terse, filler-free admission (`本当は`). - `In truth, I was still unsure, but...`
- [ ] `7/EV042/0049` - `大丈夫。もう行くと決めたから` ("It's all right. I have decided to go now.") - Uses `I've`, which falls outside Leona's allowed contractions (`I'm / don't / it's` only). - `It's all right. I have decided to go now.`
- [ ] `7/EV044/0006` - `失礼だなー。こう見えてもアンヘルちゃんはマジメなんだぞ` ("How rude! I may not look it, but Angel-chan is serious, you know.") - Adding `little` (`little Angel-chan`) is not in the JP and sounds oddly childlike for Angel. - `How rude! I may not look it, but Angel-chan here is pretty serious, you know.`
- [ ] `7/EV044/0009` - `どんなボールが飛んできても100％キャッチする、機械みたいなキーパー` ("A keeper like a machine who catches 100% of whatever ball comes flying at her.") - `catches 100% of the balls` reads awkwardly in English. - `A keeper like a machine, who catches 100% of the shots, no matter what comes flying at her.`
- [ ] `7/EV045/0006` - `はい` ("Yes.") - `Okay.` is slightly too casual for the protagonist's plain-polite register to Whip-sensei (style reference: `Yes, Sensei.` rather than casual replies). - `Yes, Sensei.`
- [ ] `7/EV045/0041` - `つまりね。歌うとき、どんな風景を思い浮かべると突き抜ける音が出せるか研究するといいの` ("In short, when you sing, you should study what scenery to picture to produce a sound that breaks through.") - `study which scenery you need to picture` is slightly stiff/literal for `風景を思い浮かべる` + `研究する`. - `In short, when you sing, figure out what scene to picture to get a sound that breaks through.`
- [ ] `7/EV045/0047` - `はい` ("Yes.") - Same register slip as `7/EV045/0006`: `Okay.` is slightly too casual when answering Whip-sensei's polite `急ぎましょう`. - `Yes, Sensei.`

## b064
- [ ] `8/EV000/0232` - って、お前も居残りだろうが！　なに帰ろうとしてるんだ！ ("Wait, you're staying after school too! Why are you trying to go home?!") - "What're you doing going home!?" is slightly clunky/literal for `なに帰ろうとしてるんだ！` - `Hey, wait, you've gotta stay after school, too! Where do you think you're going!?`
- [ ] `8/EV000/0236` - 面白い‥‥けちらしてくれる ("Amusing... I will scatter/crush you.") - "kick you aside" is an overly literal rendering of `蹴散らす` and reads a bit underwhelming for Iori - `Amusing... I will sweep you aside.`
- [ ] `8/EV000/0275` - でもたしかに、ミナのことは気になるんだよね。話しかけても全然ノってこないし ("I do worry about Mina; even when I talk to her she doesn't warm up/engage at all.") - "never joins in" suggests a group activity rather than Mina staying unresponsive when Haruka talks to her - `But yeah, I do worry about Mina. Even when I talk to her, she never opens up at all.`
- [ ] `8/EV000/0286` - ッかー！　ユリちゃんはホンマにエエ子やなあ！ ("Man! Yuri-chan really is such a good girl!") - "Wowee!" feels cartoonishly childish rather than Robert's showman register - `Aww, man! Yuri-chan, you really are such a good girl!`
- [ ] `8/EV000/0325` - スタスタスタ (brisk striding footsteps) - `*Tap, tap, tap*` sounds like tapping rather than brisk walking, blunting the setup for Junpei's "you walk too fast!" next line - `*Step, step, step*`
- [ ] `8/EV001/0011` - ほんと～？　けっこうカッコイイと思ってんじゃな～い？ ("Really? Don't you think he's pretty handsome?") - Negative phrasing ("You don't...") makes Yuri's reply ("I do not, chi!") slightly awkward in polarity and misses Mai's tag-question style - `Reeeally? You secretly think he's pretty handsome, don't you?`
- [ ] `8/EV002/0008` - っていわれてもなぁ。だったらなんで、物欲しそうに女子のほう見てたんだよ ("Even if you say that... then why were you looking over at the girls so longingly?") - "Easy for you to say" mismatches `っていわれてもなぁ` ("Even so / I hear you, but...") - `Yeah, even if you say that... Then why were you looking over at the girls all longingly?`
- [ ] `8/EV002/0023` - あらら ("Uh-oh / Whoops") - "Oh dear." sounds too prim/matronly for peppy Yuri - `Uh-oh.`
- [ ] `8/EV003/0005` - そんでまた、お揃いでなに飲んでるんだ ("And what matching thing are you two drinking this time?") - "you two matching girls" attaches `お揃いで` to the girls instead of their matching drinks - `So, what matching drinks have you two got this time?`

## b065
- [ ] `8/EV003/0021` - `もう！　そんなこと言うなら、返すっチ！` ("Geez! If you're going to say that, give it back, chi!") - Yuri uses her plain-verb + `っチ` imperative (as with `待つッチ！` in EV004) to demand her fruit milk back; "I'm taking it back, chi!" shifts the subject and also sounds ambiguously like retracting her words. - `Geez! If you're gonna say stuff like that, give it back, chi!`
- [ ] `8/EV006/0022` - `なによ、その言い方！` ("What's with that way of talking?!") - "What kind of way to talk is that!?" reads slightly awkwardly in English. - `What kind of way is that to talk!?`
- [ ] `8/EV008/0025` - `は～。一度でいいから舞になりたい！` ("Sigh... I want to be Mai, even just once!") - "just for once" means "for a change", whereas `一度でいいから` means "even just once" (as in `8/EV008/0010`). - `*Sigh*... I wanna be Mai, even just once!`
- [ ] `8/EV010/0007` - `たまには乙女らしいアタックも必要でしょ？` ("Once in a while, a girl needs a more maidenly romantic move/approach, right?") - `アタック` is wasei-eigo for making a romantic move, so "a more maidenly attack" reads slightly like a literal calque. - `Every so often, a girl needs a more maidenly approach, don't you think?`

## b066
- [ ] `8/EV011/0010` - `う‥‥出たな` ("Urk... she's appeared," like a ghost/monster sighting, setting up Mai's retort) - `She has appeared.` is stiff and uncontracted for Junpei. - `Urk... She's manifested.`
- [ ] `8/EV013/0010` - `突然声をかけるから、思わず側溝に足がハマったじゃねえか` ("You startled me so suddenly my foot got stuck in the gutter!") - `I stuck my foot in the gutter!` sounds slightly voluntary rather than accidentally catching his foot in it. - `You startled me so bad, I got my foot stuck in the gutter!`
- [ ] `8/EV014/0020` - `‥‥ほら、最後のひとつが残ってたぜ。ラッキーだったな！` ("Here, the last one was still left. Lucky you!") - `one last piece` sounds like a slice rather than a whole melon bread bun. - `...Here, there was just one left. Lucky you!`
- [ ] `8/EV016/0002` - `怖いな、はるかのボールは普通に‥‥` ("Haruka's throws are genuinely scary...") - Mirrors the Japanese right-dislocation too closely, leaving `it's seriously...` hanging without a predicate. - `Man, Haruka's throws are seriously scary...`

## b067
- [ ] `8/EV016/0022` - `戦いに挑むチャレンジ精神だ！` ("It's the challenging spirit to take on a fight!") - "that takes you into battle" shifts the phrasing slightly away from the spirit of taking on a challenge. - `It's the challenger's spirit—having the guts to take on the fight!`
- [ ] `8/EV018/0008` - `あの八神が‥‥猫に餌を‥‥！` ("Yagami, of all people... is feeding a cat...!") - "That Yagami..." is a direct calque of `あの八神が`. - `Yagami, of all people... is feeding a cat...!`
- [ ] `8/EV018/0020` - `お手本にしてもダメだと思うけど‥‥頑張ってね！` ("Even using him as a role model probably won't work... but good luck!") - "I don't think a role model's gonna help you" drops the specific reference to using Yagami as his model from `0019`. - `I don't think using him as a role model's gonna work... but good luck!`
- [ ] `8/EV019/0030` - `いつも力、力ってさ。自分はここから落ちたって死なないような体してるから無茶言うんだよ。気にすんな` ("It's always 'power, power.' He's got a body that'd survive a fall from here, so he makes unreasonable demands. Don't worry about it.") - "With a body that'd survive a fall from here, he asks the impossible." reads slightly stiff for Junpei. - `It's always "power, power." The guy's built to survive a fall from up here, so of course he asks the impossible. Forget it.`
- [ ] `8/EV023/0009` - `そんな‥‥先生に命令された友人になど、なれません` ("But... I cannot become friends with someone ordered to by a teacher.") - "ordered to by a teacher" leaves the verb awkwardly elliptical for Xiao Lon's formal voice. - `But... I cannot be friends with someone ordered to do so by a teacher.`

## b068
- [ ] `8/EV024/0011` - JP `悪いことしちゃったかなあ` ("Did I do something bad/wrong?") - Junpei offered a thoughtless platitude rather than an insult, so `say something mean` slightly misses the mark. - `Man, did I just say the wrong thing...?`
- [ ] `8/EV026/0011` - JP `ユリちょう回し蹴り！` ("Yuri Chou Roundhouse Kick!") - Uses `Super` where the glossary establishes `Chou` for Yuri's `ちょう` moves (`ちょうアッパー` -> `Chou Upper`). - `Yuri Chou Roundhouse Kick!`
- [ ] `8/EV027/0015` - JP `舞、がんばれよーーー！` ("Mai, do your best!") - `Go get 'eeeem!` implies a match/opponents and pairs less cleanly with `0017` (`I just told you to do your best, that's all.`). - `Mai! Do your beeest!`
- [ ] `8/EV029/0007` - JP `ぐすっ。...` ("*Sniffle.* ...") - Period sits outside the asterisks (`*Sniffle*.`), unlike the glossary convention (`*Scratch.*`). - `*Sniffle.* I got my milk, and I was gonna buy some bread, but then the crowd shoved me...`
- [ ] `8/EV029/0011` - JP `‥‥とりあえず着替えなくちゃいけないから、いいよ` ("...I have to get changed first anyway, so no thanks/I'm fine.") - `so that's okay` makes Haruka's polite refusal (`いいよ`) slightly ambiguous. - `...I've gotta go get changed first, so I'm fine.`
- [ ] `8/EV029/0018` - JP `うそうそ。照れ隠しだって` ("Kidding, kidding! I'm just hiding my embarrassment.") - `I'm just hiding how shy I feel.` is a bit stiff for Haruka. - `Kidding, kidding! I'm just embarrassed, okay?`

## b069
- [ ] `8/EV031/0004` - `おまえらも悪さばっかりしてんと、少しは役に立つことせぇ` ("Quit making trouble and do something useful for once") - "you lot" reads slightly British against Robert's American-English showman voice. - `How about you guys quit making trouble all the time and make yourselves useful for once?`
- [ ] `8/EV031/0005` - `せやないと、女にモテへんで？` ("Otherwise you won't be popular with girls") - "ya, y'know?" repeats the clipped syllable awkwardly and varies the spelling from "ya know!" in `8/EV031/0002`. - `Otherwise the girls are never gonna like ya!`
- [ ] `8/EV036/0007` - `‥‥群れを楽しむ餓狼か。ここは動物園のオリではないぞ？` ("A hungry wolf enjoying a pack? This is no zoo cage.") - Trailing ", you know." softens Geese's grand, contemptuous register. - `...A hungry wolf enjoying life in a pack? This is no cage in a zoo.`
- [ ] `8/EV039/0011` - `なんだ、母親か` ("Aw, it was your mom?") - "Oh, it was your mom." slightly flattens Junpei's teasing disappointment that sets up Yuri's defensive reply in `8/EV039/0012`. - `Aw, it was your mom?`
- [ ] `8/EV040/0015` - `あんたらにアンディ先生のなにがわかるのよ！` ("What do you guys know about Andy-sensei?!") - "you lot" reads slightly British for Mai in an otherwise American-English script. - `What do you guys know about Andy-sensei!?`
- [ ] `8/EV041/0012` - `はい‥‥お言葉だけで、十分うれしいです` ("Yes... just your kind words make me more than happy.") - "make me happy enough" is a slight calque of `十分うれしい` that can sound lukewarm in English. - `Yes... Your kind words alone make me more than happy.`
- [ ] `8/EV042/0004` - `でも体育減ったら、そのぶん勉強の授業が増えるぞ？` ("If there's less PE, regular classes will increase instead.") - "study classes" is a slight calque of `勉強の授業`. - `But if there's less PE, that just means more regular classes, you know?`

## b070
- [ ] `8/EV042/0020` - `くう‥‥っ` (Haruka's embarrassed groan) - `Hnngh...` sounds like physical straining and overlaps with Haruka's exertion sound `ふんぬっ` ("Hnngh!" in the style reference). - `Guh...` (or `Ugh...`)
- [ ] `8/EV043/0021` - `覚えたら、修学旅行の出し物でも使えそうじゃん` (using balloon art for a school-trip performance/act) - `a skit` suggests acting/comedy rather than a balloon-art act (`出し物`). - `If I learned how, we could even use it for an act on the school trip!`
- [ ] `8/EV043/0022` - `出し物に？` (echoing `0021`) - Same `skit` mismatch with balloon art. - `For an act?`
- [ ] `8/EV043/0028` - `じゃあ、今度、時間がある時に教えてくれよ。楽しみにしてるぜ` (teach me next time you have free time) - `sometime when we've got time` repeats "time" awkwardly. - `Okay, teach me sometime when you're free. I'm looking forward to it!`
- [ ] `8/EV043/0037` - `‥‥怒られちゃったぜ` (got chewed out / made her mad) - `...I got scolded, man.` is slightly stiff/calqued for Junpei, and his style reference places `Man,` at the start rather than as a trailing tag. - `...Man, she chewed me out.`
- [ ] `8/EV051/0005` - `美人ガイドだなんて、恥ずかしいです‥‥` (being called a beautiful guide is embarrassing/flattering) - `you make me blush...` repeats Haruka's `You're kinda making me blush.` three lines earlier (`8/EV051/0002`). - `Beautiful? Oh my, you flatter me...`
- [ ] `8/EV053/0004` - `そういう意味じゃないの！　豪華な食事ってこと！` (meaning the inn's meals are fancy) - Singular `a fancy meal` is slightly off when referring to the inn's meals in general (`旅館の食事` in `0002`). - `That's not what I meant! I'm saying the food here is fancy!`
- [ ] `8/EV056/0012` - `腕によりをかけて、介抱しちゃいますから` (spare no effort tending to you) - Bare `nursing you` has an awkward secondary sense right before Junpei's flirtation and Haruka's "perv" line (D8). - `I will put my whole heart into tending to you!`
- [ ] `8/EV056/0013` - `あの、俺バス酔いしたみたいっす、むしろいろはさんに酔って` (wordplay on motion sickness / being intoxicated by Iroha) - Switches from `carsick` (`8/EV056/0008`–`0009`) to `bus-sick` mid-conversation, even though `carsick` -> `lovesick` keeps the same pun. - `Um, I think I'm carsick. Or should I say, lovesick for you, Iroha-san...`
- [ ] `8/EV058/0002` - `‥‥お父さんとお兄ちゃん、元気かなぁと思って` (wondering how Dad and big brother are doing) - `my dad and my big brother` contrasts slightly with bare `Mom` on the next line (`8/EV058/0003`). - `...I was just wondering how Dad and my big brother are doing.`

## b071
- [ ] `8/EV064/0006` - `本当に困ってるのよ！` ("It really is a problem!") - "I really am having trouble!" sounds like she is struggling with a task rather than genuinely annoyed by guys hitting on her. - `It really is a problem!`
- [ ] `8/EV065/0002` - `ずいぶんおおげさだな！　でも、楽しんでるならよかったぜ` ("You're exaggerating a bit! Still, I'm glad you're having fun") - "laying it on a bit thick" implies insincere flattery rather than melodrama (`おおげさ`). - `Talk about dramatic! Still, I'm glad you're having fun.`
- [ ] `8/EV066/0006` - `あらあらお嬢様、涙で顔が濡れてますよ。拭いて差し上げますね` ("Oh my, my lady, your face is wet with tears...") - "Oh my, my lady," bumps awkwardly on the repeated "my". - `Oh dear, my lady, your face is wet with tears. Allow me to wipe it for you.`
- [ ] `8/EV067/0014` - `ううっ` (deflated whimper when Mina does not laugh) - "Oooh..." reads like amazement rather than dismay. - `Uugh...`
- [ ] `8/EV069/0000` - `お嬢さまは、この中に恋人はいらっしゃらないのですか？` ("My lady, do you not have a sweetheart among everyone here?") - "is your sweetheart not among the people here?" presupposes Mai already has a sweetheart, which sits slightly awkwardly before Mai's "I don't have one of those!" - `My lady, do you not have a sweetheart among everyone here?`
- [ ] `8/EV070/0001` - `はい。楽しいばかりで、なにも苦痛はございません` ("Yes. It's nothing but fun, so it's no strain at all") - "I feel no pain at all" is slightly literal for `苦痛` (discomfort/fatigue from walking). - `Yes. It is nothing but fun, so I feel no fatigue at all.`
- [ ] `8/EV071/0014` - `（いろはさん人気爆発だな‥‥）` ("(Iroha-san's a huge hit...)") - "popularity is exploding" is a slightly literal calque of `人気爆発`. - `(Iroha-san's a huge hit...)`
- [ ] `8/EV074/0001` - `わたしが問題なんて起こすわけないでしょ。{given}君の方が危ないんじゃない？` ("As if I'd cause trouble. Aren't you the one we need to watch out for, {given}-kun?") - "the risky one" reads a little stiffly here. - `As if I'd cause any trouble. Aren't you the one we need to watch out for, {given}-kun?`
