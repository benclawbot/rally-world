/* Original compact route signs. Runtime events contain only authored phrase text,
 * so classify that exact text, never predict new directions or distances. */
function rallyPaceSignsV112(note){
 const paths={
  '6':{line:'M24 43 L24 30 Q24 20 28 13 L33 5',tip:'M23 9 L35 2 L38 16Z'},
  '5':{line:'M24 43 L24 30 Q24 21 33 14 L39 7',tip:'M27 7 L42 3 L41 18Z'},
  '4':{line:'M20 43 L20 29 Q20 20 30 16 L41 12',tip:'M31 5 L46 10 L36 21Z'},
  '3':{line:'M17 43 L17 26 Q17 18 28 18 L42 18',tip:'M34 8 L47 18 L34 28Z'},
  '2':{line:'M14 43 L14 26 Q14 12 27 12 Q35 12 41 25',tip:'M29 22 L44 30 L45 15Z'},
  '1':{line:'M12 43 L12 24 Q12 10 25 10 Q39 10 39 29 L39 33',tip:'M29 27 L39 42 L49 27Z'},
  'HP':{line:'M12 43 L12 16 Q12 7 25 7 Q38 7 38 17 L38 35',tip:'M28 31 L38 46 L48 31Z'},
  'SQ':{line:'M14 43 L14 15 L40 15',tip:'M33 5 L47 15 L33 25Z'}
 };
 const icon=(shape,mirror=false)=>'<svg aria-hidden="true" viewBox="0 0 50 50" xmlns="http://www.w3.org/2000/svg"><g '+(mirror?'transform="translate(50 0) scale(-1 1)"':'')+'>'+shape+'</g></svg>';
 const line=(d,w=3.5)=>'<path d="'+d+'" fill="none" stroke="currentColor" stroke-width="'+w+'" stroke-linecap="round" stroke-linejoin="round"/>';
 const fill=d=>'<path d="'+d+'" fill="currentColor"/>';
 const turn=(g,left)=>icon(line(paths[g].line,7.3)+fill(paths[g].tip),left);
 const caution=icon(line('M25 5 L45 42 H5 Z')+line('M25 18 V28',5)+fill('M22.5 33h5v5h-5Z'));
 const snow=icon(line('M25 6 V44 M8 16 L42 34 M8 34 L42 16 M19 9 L25 15 L31 9 M19 41 L25 35 L31 41 M8 23 L15 20 L14 12 M42 27 L35 30 L36 38 M8 27 L15 30 L14 38 M42 23 L35 20 L36 12',2.8));
 const water=icon(fill('M25 4 C19 15 12 23 12 31 A13 13 0 0 0 38 31 C38 23 31 15 25 4Z')+'<path d="M18 31q0 8 8 8" fill="none" stroke="#183d4b" stroke-width="3" stroke-linecap="round"/>');
 const gravel=icon(fill('M6 37 L12 25 L22 25 L25 37Z M20 23 L26 11 L35 13 L39 23Z M29 41 L36 28 L43 31 L46 42Z M6 17 L11 11 L16 13 L18 19Z'));
 const road=icon(fill('M19 5 H31 L43 45 H7 Z')+'<path d="M25 10 V20 M25 27 V40" stroke="#183d4b" stroke-width="3" stroke-dasharray="5 4"/>');
 const crest=icon(line('M5 35 Q13 35 18 22 Q25 6 32 22 Q37 35 45 35',5));
 const jump=icon(line('M4 37 L17 22 M32 36 L45 36',5)+line('M16 16 Q26 4 39 23',3)+fill('M31 20 L43 26 L40 14Z'));
 const finish=icon(line('M10 45 V7',4)+fill('M12 8H24V18H12ZM24 18H36V28H24ZM36 8H46V18H36ZM12 28H24V38H12ZM36 28H46V38H36Z'));
 const words={one:'1',two:'2',three:'3',four:'4',five:'5',six:'6'};
 const out=[];
 const card=(kind,svg,g='',danger=false)=>{
  out.push('<div class="pace-sign" aria-hidden="true" data-kind="'+(danger?'hazard':kind)+'" data-grade="'+g+'" data-next="'+(out.length?'true':'false')+'">'+svg+'<span class="pace-grade">'+g+'</span></div>');
 };
 for(const e of note.events?.length?note.events:[note]){
  const t=String(e.text||'').toLowerCase();
  const bend=/^(left|right) (one|two|three|four|five|six)\b/.exec(t),hp=/^(hairpin|square) (left|right)\b/.exec(t);
  if(bend){const g=words[bend[2]];card('turn',turn(g,bend[1]==='left'),g);}
  else if(hp){const g=hp[1]==='hairpin'?'HP':'SQ';card('turn',turn(g,hp[2]==='left'),g);}
  else if(t.includes('jump'))card('crest',jump,'',t.includes('caution'));
  else if(t.includes('crest'))card('crest',crest,'',t.includes('caution'));
  else if(t.includes('finish'))card('finish',finish);
  else if(/ice|snow/.test(t))card('surface',snow,'',t.includes('caution'));
  else if(/water splash/.test(t))card('surface',water,'',true);
  else if(/gravel/.test(t))card('surface',gravel);
  else if(/tarmac/.test(t))card('surface',road,'',/slippery|caution/.test(t));
  else if(t.includes('grip improves'))card('surface',icon(line('M7 35 L21 21 L30 30 L44 9',5)+fill('M32 9 H44 V21Z')));
  else card('hazard',caution);
  const distance=/\b(\d{1,4}) meters\b/.exec(t);
  if(distance)out.push('<span class="pace-distance" aria-hidden="true">'+distance[1]+'</span>');
 }
 // A straight distance may belong to the compound note rather than to an event.
 const distance=String(note.text||'').match(/, (\d{1,4}) meters$/);
 if(distance&&!out.some(x=>x.includes('pace-distance')))out.push('<span class="pace-distance" aria-hidden="true">'+distance[1]+'</span>');
 return out.join('');
}
