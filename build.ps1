# Puts the whole game into one file: grammar-knight-offline.html
$r = "$PWD"; $utf8 = New-Object Text.UTF8Encoding $false
$h = [IO.File]::ReadAllText("$r\index.html")
foreach ($n in 'andika-400', 'andika-700', 'lilita') { $h = $h.Replace("url(lib/$n.woff2)", "url(data:font/woff2;base64," + [Convert]::ToBase64String([IO.File]::ReadAllBytes("$r\lib\$n.woff2")) + ")") }
foreach ($s in 'lib/three.min.js', 'questions.js', 'voice.js', 'audio.js', 'meshes.js', 'models.js', 'lessons.js', 'game.js') { $h = $h.Replace("<script src=`"$s`"></script>", "<script>`n" + [IO.File]::ReadAllText("$r\$s").Replace('</script', '<\/script') + "`n</script>") }
$h = $h.Replace('<script src="music.js" async></script>', "<script>`n" + [IO.File]::ReadAllText("$r\music.js") + "`n</script>")
$h = $h.Replace("<link rel=`"manifest`" href=`"manifest.webmanifest`">`n", '')
foreach ($n in 'icon-48', 'icon-192', 'apple-touch-icon') { $h = $h.Replace("href=`"icons/$n.png`"", "href=`"data:image/png;base64," + [Convert]::ToBase64String([IO.File]::ReadAllBytes("$r\icons\$n.png")) + "`"") }
[IO.File]::WriteAllText("$r\grammar-knight-offline.html", $h, $utf8)