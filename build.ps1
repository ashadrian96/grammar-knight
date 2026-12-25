# Puts the whole game into one file: grammar-knight-offline.html
$r = "$PWD"; $utf8 = New-Object Text.UTF8Encoding $false
# First every big file gets its mark (?v=...), so that devices fetch it again when it has changed. tools/stamp.py does the same.
$ver = @{}; $sha = [Security.Cryptography.SHA1]::Create(); foreach ($d in 'lib', 'real', 'shapes') { foreach ($f in Get-ChildItem "$r\$d\*.js") { $ver["$d/$($f.Name)"] = '' } }; $ver['music.js'] = ''; $ver['voice1.js'] = ''; $ver['voice.js'] = ''
$h = [IO.File]::ReadAllText("$r\index.html"); foreach ($k in @($ver.Keys)) { $ver[$k] = -join ($sha.ComputeHash([IO.File]::ReadAllBytes("$r\$k"))[0..3] | ForEach-Object { $_.ToString('x2') }) }
$map = '/*VER*/{' + (($ver.Keys | Sort-Object | ForEach-Object { "'$_':'$($ver[$_])'" }) -join ',') + '}/*END*/'; $h = [regex]::Replace($h, '(?s)/\*VER\*/.*?/\*END\*/', $map); $h = [regex]::Replace($h, '(<script src="[\w/.-]+?)\?v=\w+"', '$1"')
foreach ($k in $ver.Keys) { $h = $h.Replace("<script src=`"$k`"", "<script src=`"$k`?v=$($ver[$k])`"") }; [IO.File]::WriteAllText("$r\index.html", $h, $utf8)
$h = [regex]::Replace($h, '(<script src="[\w/.-]+?)\?v=\w+"', '$1"').Replace('src="shapes/core.js"', 'src="meshes.js"') # all the models at once
foreach ($n in 'andika-400', 'andika-700', 'lilita') { $h = $h.Replace("url(lib/$n.woff2)", "url(data:font/woff2;base64," + [Convert]::ToBase64String([IO.File]::ReadAllBytes("$r\lib\$n.woff2")) + ")") }
foreach ($s in 'lib/three.min.js', 'questions.js', 'audio.js', 'meshes.js', 'load.js', 'act.js', 'anime.js', 'cast/rosa.js', 'cast/princess.js', 'cast/gold.js', 'cast/wizard.js', 'cast/ninja.js', 'cast/panda.js', 'cast/robot.js', 'cast/artiea.js', 'real/leo.js', 'real/leo_body.js', 'models.js', 'look.js', 'real.js', 'fx.js', 'lessons.js', 'shows.js', 'laser.js', 'lib/peerjs.min.js', 'lib/qrcode.js', 'multi.js', 'turns.js', 'game.js') { $h = $h.Replace("<script src=`"$s`"></script>", "<script>`n" + [IO.File]::ReadAllText("$r\$s").Replace('</script', '<\/script') + "`n</script>") }
# The pictures of every world, the music and the voices: inside the file, because it cannot load them later
# The bodies and painted faces of the others are fetched late on the web. Here they come right before the models.
$c = ''; foreach ($n in 'rosa', 'princess', 'gold', 'wizard', 'ninja', 'panda', 'robot', 'artiea') { foreach ($e in '', '_body') { if (Test-Path "$r\real\$n$e.js") { $c += "<script>`n" + [IO.File]::ReadAllText("$r\real\$n$e.js") + "`n</script>`n" } } }; $h = $h.Replace("<!-- cast -->", $c)
$w = ''; foreach ($s in 'real/all.js', 'real/w0.js', 'real/w1.js', 'real/w2.js', 'real/w3.js', 'real/w4.js', 'real/scans.js', 'real/high.js') { $w += "<script>`n" + [IO.File]::ReadAllText("$r\$s") + "`n</script>`n" }; $h = $h.Replace("<!-- worlds -->", $w)
$w = ''; foreach ($s in 'music.js', 'voice1.js', 'voice.js') { $w += "<script>`n" + [IO.File]::ReadAllText("$r\$s") + "`n</script>`n" }; $h = $h.Replace("<!-- sounds -->", $w)
$h = $h.Replace("<link rel=`"manifest`" href=`"manifest.webmanifest`">`n", '')
foreach ($n in 'icon-48', 'icon-192', 'apple-touch-icon') { $h = $h.Replace("href=`"icons/$n.png?i=2`"", "href=`"data:image/png;base64," + [Convert]::ToBase64String([IO.File]::ReadAllBytes("$r\icons\$n.png")) + "`"") }
[IO.File]::WriteAllText("$r\grammar-knight-offline.html", $h, $utf8)