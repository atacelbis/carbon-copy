import assert from 'node:assert/strict'
import {readFileSync, readdirSync} from 'node:fs'
import * as nro from '@tootallnate/nro'
import * as rom from '@tootallnate/romfs'

const file=new Blob([readFileSync('carbon-copy.nro')])
assert(await nro.isNRO(file))
const meta=await nro.extractNACP(file)
assert.equal(meta.title,'Carbon Copy')
const assets=await nro.decode(file)
assert.deepEqual(Buffer.from(await assets.icon.arrayBuffer()),readFileSync('icon.jpg'))
const tree=await rom.decode(assets.romfs)
const files=readdirSync('romfs')
for(const name of files){
 assert(tree[name] instanceof Blob,name)
 assert.deepEqual(Buffer.from(await tree[name].arrayBuffer()),readFileSync('romfs/'+name),name)
}
assert(tree['main.js'] && tree['runtime.js.map'])
assert.equal(files.filter(n=>n.endsWith('.mp3')).length,5)
console.log('Verified embedded runtime, metadata, icon and '+files.length+' game files.')
