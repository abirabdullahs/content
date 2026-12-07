(function(){
'use strict';

var LET=['ক','খ','গ','ঘ','ঙ','চ'];
var app=document.getElementById('app'),CFG=null,CH={};

var bn=function(n){
  return String(n).replace(/\d/g,function(d){
    return '০১২৩৪৫৬৭৮৯'[d]
  })
};

var esc=function(s){
  return String(s==null?'':s).replace(/[&<>"]/g,function(c){
    return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]
  })
};

function getJSON(u){
  return fetch(u,{cache:'no-cache'}).then(function(r){
    if(!r.ok)throw new Error(u+' → '+r.status);
    return r.json()
  })
}

function lsGet(k,d){
  try{
    var v=localStorage.getItem(k);
    return v?JSON.parse(v):d
  }catch(e){return d}
}

function lsSet(k,v){
  try{localStorage.setItem(k,JSON.stringify(v))}
  catch(e){}
}

/* ---------- menu ---------- */

function buildMenu(cur){
  var h='<h3>Radiance Learning <button class="btn" id="mclose" aria-label="মেনু বন্ধ করুন">✕</button></h3><a class="item menu-home" href="#/"><span class="tx">হোম</span></a>';

  CFG.papers.forEach(function(p){
    h+='<div class="paper">'+esc(p.title)+'</div>';

    p.chapters.forEach(function(c){
      var open=cur&&cur.ch===c.id?' open':'';

      h+='<details'+open+'><summary>'+bn(c.no)+'. '+esc(c.title)+'</summary>';

      if(!c.lectures||!c.lectures.length){
        h+='<div class="empty">লেকচার শীঘ্রই আসছে</div>';
      }else{
        c.lectures.forEach(function(l){
          h+='<a href="#/'+c.id+'/'+l.id+'" class="'+(cur&&cur.ch===c.id&&cur.lec===l.id?'on':'')+'">'+esc(l.title)+'</a>'
        });
      }

      h+='</details>';
    });
  });

  document.getElementById('menu').innerHTML=h;
}

function menu(open){
  document.getElementById('mbg').classList.toggle('open',open)
}

document.getElementById('mbtn').onclick=function(){
  menu(true)
};

document.getElementById('mbg').addEventListener('click',function(e){
  if(e.target.id==='mbg'||e.target.id==='mclose'||e.target.closest('a[href]')){
    menu(false)
  }
});

/* ---------- router ---------- */

function route(){
  var p=location.hash.replace(/^#\/?/,'').split('/').filter(Boolean).map(decodeURIComponent);

  var ch=p[0]&&CH[p[0]];
  var lec=ch&&p[1]&&ch.lectures.filter(function(l){
    return l.id===p[1]
  })[0];

  buildMenu({ch:ch&&ch.id,lec:lec&&lec.id});
  menu(false);
  window.scrollTo(0,0);

  if(!p.length)return home();
  if(!ch)return nf();
  if(!p[1])return chapter(ch);
  if(!lec)return nf();
  if(!p[2])return lecture(ch,lec);
  if(p[2]==='mcq')return mcq(ch,lec);
  if(p[2]==='cq')return cq(ch,lec);

  nf();
}

function crumbs(a){
  return '<div class="crumbs">'+a.map(function(x){
    return x[1]?'<a href="'+x[1]+'">'+esc(x[0])+'</a>':'<span>'+esc(x[0])+'</span>'
  }).join(' <span>›</span> ')+'</div>'
}

function nf(){
  app.innerHTML='<div class="note">পেজ পাওয়া যায়নি। <a class="btn primary" href="#/">হোমে যাও</a></div>';
  document.title='HSC রসায়ন';
}

/* ---------- home ---------- */

function home(){
  document.title='HSC রসায়ন';

  var chapterCount=0,lectureCount=0;

  CFG.papers.forEach(function(p){
    chapterCount+=p.chapters.length;

    p.chapters.forEach(function(c){
      lectureCount+=(c.lectures||[]).length
    });
  });

  var h='<section class="hero">'+
    '<p class="eyebrow"><span></span>RADIANCE LEARNING</p>'+
    '<h1>রসায়ন শেখা হোক<br>সহজ ও গোছানো</h1>'+
    '<p class="hero-lead">HSC রসায়নের অধ্যায়, লেকচার ও অনুশীলন—সবকিছু এক জায়গায়, নিজের গতিতে।</p>'+
    '<div class="hero-row">'+
    '<a class="hero-cta" href="#/gunogoto-roshayon">পড়া শুরু করুন</a>'+
    '<div class="hero-stats">'+
    '<div><strong>'+bn(chapterCount)+'</strong><span>টি অধ্যায়</span></div>'+
    '<div><strong>'+bn(lectureCount)+'</strong><span>টি লেকচার</span></div>'+
    '<div><strong>'+bn(CFG.papers.length)+'</strong><span>টি পত্র</span></div>'+
    '</div></div></section>';

  h+='<section class="library">'+
    '<div class="library-heading">'+
    '<div><p class="eyebrow">আপনার পাঠ্যসূচি</p>'+
    '<h2>কোথা থেকে শুরু করবেন?</h2></div>'+
    '<p>পত্র বেছে নিয়ে অধ্যায়ে প্রবেশ করুন</p>'+
    '</div>';

  CFG.papers.forEach(function(p){

    var available=p.chapters.filter(function(c){
      return c.lectures&&c.lectures.length
    }).length;

    h+='<section class="paper-section">'+
      '<div class="paper-heading">'+
      '<span class="paper-index">'+bn(p.id==='p1'?1:2)+'</span>'+
      '<div><p>HSC CHEMISTRY</p><h3>'+esc(p.title)+'</h3></div>'+
      '<span class="paper-count">'+bn(available)+'/'+bn(p.chapters.length)+' অধ্যায় প্রস্তুত</span>'+
      '</div><div class="chapter-grid">';

    p.chapters.forEach(function(c){

      var n=(c.lectures||[]).length;

      h+='<a class="chapter-card'+(n?' ready':' upcoming')+'" href="#/'+c.id+'">'+
        '<span class="chapter-top">'+
        '<span class="chapter-no">'+bn(c.no)+'</span>'+
        '<span class="chapter-state'+(n?' live':'')+'">'+(n?'শুরু করুন':'শীঘ্রই আসছে')+'</span>'+
        '</span>'+
        '<span class="chapter-title">'+esc(c.title)+'</span>'+
        '<span class="chapter-foot">'+(n?bn(n)+'টি লেকচার':'কনটেন্ট প্রস্তুত হচ্ছে')+
        '<span aria-hidden="true">↗</span></span></a>';

    });

    h+='</div></section>';
  });

  app.innerHTML=h+'</section>'+
    '<footer class="site-footer">'+
    '<span class="footer-mark">R</span>'+
    '<span>Radiance Learning <small>জ্ঞান হোক আলোর মতো</small></span>'+
    '</footer>';
}

/* ---------- chapter ---------- */

function chapter(c){
  document.title=c.title;

  var h=crumbs([['হোম','#/'],[c.title]])+
    '<h1 class="pt">'+esc(c.title)+'</h1>';

  if(!c.lectures.length){
    h+='<div class="note">এই অধ্যায়ের লেকচার এখনো যোগ করা হয়নি।</div>';
  }else{
    h+='<div class="list">';

    c.lectures.forEach(function(l,i){
      h+='<a class="item" href="#/'+c.id+'/'+l.id+'">'+
        '<span class="no">'+bn(i+1)+'</span>'+
        '<span class="tx">'+esc(l.title)+'</span>'+
        '<span class="ar">›</span></a>';
    });

    h+='</div>';
  }

  app.innerHTML=h;
}

/* ---------- lecture ---------- */

function lecture(c,l){
  document.title=l.title;

  var b='#/'+c.id+'/'+l.id;

  app.innerHTML=
    crumbs([['হোম','#/'],[c.title,'#/'+c.id],[l.title]])+
    '<h1 class="pt">'+esc(l.title)+'</h1>'+
    '<div class="two">'+
    '<a class="big" href="'+b+'/mcq">'+
    'MCQ'+
    '<small>সব প্রশ্ন এক পেজে</small>'+
    '<span class="big-meta" id="mcq-meta">টপিক ও প্রশ্নের তথ্য লোড হচ্ছে…</span>'+
    '</a>'+
    '<a class="big" href="'+b+'/cq">'+
    'CQ'+
    '<small>প্রশ্ন ও সমাধান</small>'+
    '<span class="big-meta" id="cq-meta">CQ-এর তথ্য লোড হচ্ছে…</span>'+
    '</a></div>';

  getJSON('data/'+c.id+'/'+l.id+'.json').then(function(d){

    var qs=d.mcq||[];
    var seen={};

    qs.forEach(function(q){
      var t=String(q.topic||'').trim();
      if(t)seen[t]=true;
    });

    var topicCount=Object.keys(seen).length;

    var meta=document.getElementById('mcq-meta');

    if(meta){
      meta.textContent=bn(topicCount)+'টি টপিক · '+bn(qs.length)+'টি MCQ';
    }

  }).catch(function(){

    var meta=document.getElementById('mcq-meta');

    if(meta){
      meta.textContent='প্রশ্নের তথ্য পাওয়া যায়নি';
    }

  });

  getJSON('data/'+c.id+'/'+l.id+'-cq.json').then(function(d){

    var topics=d.topics||[];
    var count=topics.reduce(function(total,topic){
      return total+(topic.questions||[]).length;
    },0);
    var meta=document.getElementById('cq-meta');

    if(meta){
      meta.textContent=bn(count)+'টি CQ · '+bn(topics.length)+'টি টপিক';
    }

  }).catch(function(){

    var meta=document.getElementById('cq-meta');

    if(meta){
      meta.textContent='CQ-এর তথ্য পাওয়া যায়নি';
    }

  });
}

/* ---------- CQ ---------- */

function cq(c,l){
  document.title=l.title+' – CQ';

  var cr=crumbs([
    ['হোম','#/'],
    [c.title,'#/'+c.id],
    [l.title,'#/'+c.id+'/'+l.id],
    ['CQ']
  ]);

  app.innerHTML=cr+'<div class="note">লোড হচ্ছে…</div>';

  getJSON('data/'+c.id+'/'+l.id+'-cq.json').then(function(d){

    var topics=d.topics||[];
    var count=topics.reduce(function(total,topic){
      return total+(topic.questions||[]).length;
    },0);
    var h=cr+
      '<h1 class="pt">'+esc(l.title)+' – CQ</h1>'+
      (count?
        '<div class="tb cq-toolbar">'+
        '<div class="st">'+bn(count)+'টি CQ · '+bn(topics.length)+'টি টপিক</div>'+
        '<button class="btn primary" id="cq-jump" type="button">☰ টপিকে যান</button>'+
        '</div>'
        :
        ''
      )+
      '<p class="cq-intro">প্রতিটি প্রশ্নের উত্তর দেখতে “উত্তর দেখুন” বাটনে চাপ দিন।</p>';

    topics.forEach(function(topic,ti){
      var questions=topic.questions||[];

      h+='<section class="cq-topic" id="cq-topic-'+ti+'">'+
        '<h2 class="cq-topic-title">'+esc(topic.title)+'</h2>';

      questions.forEach(function(q,qi){
        h+='<article class="cq-card" id="cq-'+ti+'-'+qi+'">'+
          '<div class="meta">'+
          '<span class="chip">CQ '+bn(q.num)+'</span>'+
          (q.ref?'<span>'+esc(q.ref)+'</span>':'')+
          '</div>'+
          (q.stimulus?'<div class="cq-stimulus">'+q.stimulus+'</div>':'');

        if(q.parts&&q.parts.length){
          h+='<div class="cq-parts">';

          q.parts.forEach(function(part){
            h+='<div class="cq-part">'+
              '<span class="cq-part-label">'+esc(part.label)+'</span>'+
              '<p>'+esc(part.prompt)+'</p>'+
              (part.marks?'<span class="cq-marks">'+esc(part.marks)+' নম্বর</span>':'')+
              '</div>';
          });

          h+='</div>';
        }

        if(q.answer){
          h+='<details class="cq-answer">'+
            '<summary>উত্তর দেখুন</summary>'+
            '<div class="cq-answer-body">'+q.answer+'</div>'+
            '</details>';
        }

        h+='</article>';
      });

      h+='</section>';
    });

    if(!count){
      h+='<div class="note">এই লেকচারে এখনো CQ যোগ করা হয়নি।</div>';
    }

    var u=(d.drive||'').trim();
    if(u){
      h+='<div class="cq-source"><a class="btn" href="'+esc(u)+'" target="_blank" rel="noopener">Drive এ পুরো CQ দেখুন ↗</a></div>';
    }

    app.innerHTML=h;

    var jumpButton=document.getElementById('cq-jump');

    if(jumpButton){
      var sheet=document.getElementById('sheetbg');
      sheet.className='sbg';

      function closeTopicSheet(){
        sheet.classList.remove('open');
        jumpButton.focus();
      }

      jumpButton.onclick=function(){
        var choices='';

        topics.forEach(function(topic,i){
          choices+='<button class="item cq-jump-item" type="button" data-cq-topic="'+i+'">'+
            '<span class="no">'+bn(i+1)+'</span>'+
            '<span class="tx">'+esc(topic.title)+
            '<small>'+bn((topic.questions||[]).length)+'টি CQ</small></span>'+
            '<span class="ar">›</span></button>';
        });

        sheet.innerHTML='<div class="sheet" role="dialog" aria-modal="true" aria-labelledby="cq-jump-title">'+
          '<div class="hd"><div class="r">'+
          '<h2 id="cq-jump-title">টপিক বেছে নিন</h2>'+
          '<button class="btn" id="cq-jump-close" type="button" aria-label="জাম্প মেনু বন্ধ করুন">✕</button>'+
          '</div></div>'+
          '<div class="bd"><div class="list cq-jump-list">'+choices+'</div></div>'+
          '</div>';
        sheet.classList.add('open');
        document.getElementById('cq-jump-close').focus();

        sheet.onclick=function(e){
          var target=e.target;
          var choice=target.closest('button[data-cq-topic]');

          if(target===sheet||target.id==='cq-jump-close'){
            closeTopicSheet();
            return;
          }

          if(choice){
            var section=document.getElementById('cq-topic-'+choice.dataset.cqTopic);
            closeTopicSheet();

            if(section){
              section.scrollIntoView({behavior:'smooth',block:'start'});
            }
          }
        };

        sheet.onkeydown=function(e){
          if(e.key==='Escape'){
            closeTopicSheet();
            return;
          }

          if(e.key==='Tab'){
            var focusable=sheet.querySelectorAll('button:not([disabled])');
            var first=focusable[0];
            var last=focusable[focusable.length-1];

            if(e.shiftKey&&document.activeElement===first){
              e.preventDefault();
              last.focus();
            }else if(!e.shiftKey&&document.activeElement===last){
              e.preventDefault();
              first.focus();
            }
          }
        };
      };
    }

  }).catch(function(e){
    loadErr(e,cr)
  });
}

function loadErr(e,cr){
  var f=location.protocol==='file:';

  app.innerHTML=(cr||'')+
    '<div class="note err"><b>ডেটা লোড হয়নি।</b><br>'+
    (f?
      'ফাইল সরাসরি (file://) খুললে JSON লোড হয় না। প্রজেক্ট ফোল্ডারে <code>serve.bat</code> (Windows) বা <code>./serve.sh</code> চালিয়ে <code>http://localhost:8000</code> খুলুন, অথবা GitHub Pages / Netlify তে আপলোড করুন।'
      :
      'ফাইল পাওয়া যায়নি বা JSON এ ভুল আছে।'
    )+
    '<br><small>'+esc(e&&e.message)+'</small></div>';
}

/* ---------- MCQ ---------- */

function mcq(c,l){
  document.title=l.title+' – MCQ';

  var cr=crumbs([
    ['হোম','#/'],
    [c.title,'#/'+c.id],
    [l.title,'#/'+c.id+'/'+l.id],
    ['MCQ']
  ]);

  app.innerHTML=cr+'<div class="note">লোড হচ্ছে…</div>';

  getJSON('data/'+c.id+'/'+l.id+'.json').then(function(d){
    mcqPage(c,l,d,cr);
  }).catch(function(e){
    loadErr(e,cr);
  });
}

function mcqPage(c,l,d,cr){

  var Q=(d.mcq||[]).map(function(q,i){

    var a=q.answer,opts=q.options||[];

    if(typeof a==='string'){
      var p=LET.indexOf(a.trim());
      if(p<0)p='abcdef'.indexOf(a.trim().toLowerCase());
      a=p;
    }

    return {
      key:String(q.id||q.num||i+1),
      num:q.num||i+1,
      topic:q.topic||'',
      q:q.q||'',
      ref:q.ref||'',
      options:opts,
      answer:a,
      solve:q.solve||''
    };
  });

  if(!Q.length){
    app.innerHTML=cr+
      '<h1 class="pt">'+esc(l.title)+' – MCQ</h1>'+
      '<div class="note">এই লেকচারে এখনো MCQ যোগ করা হয়নি।</div>';
    return;
  }

  var SK='mcq:'+c.id+'/'+l.id;
  var ans=lsGet(SK,{});

  function card(i){

    var q=Q[i],sel=ans[q.key],done=sel!==undefined;

    var h='<div class="q" id="q'+i+'">'+
      '<div class="meta">'+
      '<span class="chip">প্রশ্ন '+bn(q.num)+'</span>'+
      (q.ref?'<span>'+q.ref+'</span>':'')+
      '</div>'+
      '<p class="qt">'+q.q+'</p>'+
      '<div class="opts">';

    q.options.forEach(function(o,k){

      var cls='opt';

      if(done){
        if(k===q.answer)cls+=' correct';
        else if(k===sel)cls+=' wrong';
      }

      h+='<button class="'+cls+'" data-q="'+i+'" data-k="'+k+'"'+
        (done?' disabled':'')+'>'+
        '<span class="l">'+LET[k]+'</span>'+
        '<span class="t">'+o+'</span>'+
        '</button>';
    });

    h+='</div>';

    if(done){

      var ok=sel===q.answer;

      h+='<div class="fb '+(ok?'ok':'bad')+'">'+
        (ok?'✔ সঠিক উত্তর!':'✘ ভুল উত্তর')+
        '<small>সঠিক উত্তর: ('+LET[q.answer]+') '+q.options[q.answer]+'</small>'+
        '</div>';

      if(q.solve){
        h+='<div class="solve"><h4>SOLVE</h4>'+q.solve+'</div>';
      }
    }

    return h+'</div>';
  }

  var body='',lastT=null,topics=[];

  Q.forEach(function(q,i){

    if(q.topic&&q.topic!==lastT){
      lastT=q.topic;
      topics.push({t:q.topic,i:i});

      body+='<div class="tpc" id="t'+(topics.length-1)+'">'+
        esc(q.topic)+'</div>';
    }

    body+=card(i);
  });

  app.innerHTML=cr+
    '<h1 class="pt">'+esc(l.title)+' – MCQ</h1>'+
    '<div class="tb">'+
    '<div class="st" id="st"></div>'+
    '<button class="btn primary" id="jb">☰ জাম্প</button>'+
    '<div class="scale" id="sc" aria-hidden="true"></div>'+
    '</div>'+
    '<div id="qs">'+body+'</div>'+
    '<div class="sheet-host"></div>';

  var sheet=document.getElementById('sheetbg');
  sheet.className='sbg';

  function stats(){

    var s={c:0,w:0};

    Q.forEach(function(q){
      var a=ans[q.key];

      if(a!==undefined){
        a===q.answer?s.c++:s.w++;
      }
    });

    return s;
  }

  function upd(){

    var s=stats(),t='';

    Q.forEach(function(q){

      var a=ans[q.key];

      t+='<i'+
        (a===undefined?'':(a===q.answer?' class="c"':' class="w"'))+
        '></i>';
    });

    document.getElementById('st').innerHTML=
      '<span class="c">✔ '+bn(s.c)+'</span>'+
      '<span class="w">✘ '+bn(s.w)+'</span>'+
      '<span class="tot">/ '+bn(Q.length)+'</span>';

    document.getElementById('sc').innerHTML=t;
  }

  upd();

  /* Answer checking */

  document.getElementById('qs').onclick=function(e){

    var b=e.target.closest('.opt');

    if(!b||b.disabled)return;

    var i=+b.dataset.q;

    ans[Q[i].key]=+b.dataset.k;

    lsSet(SK,ans);

    var el=document.getElementById('q'+i);
    var t=document.createElement('div');

    t.innerHTML=card(i);

    el.replaceWith(t.firstChild);

    upd();
  };

  /* Jump navigation */

  function goto_(id){

    var el=document.getElementById(id);

    if(el){
      sheet.classList.remove('open');
      el.scrollIntoView({
        behavior:'smooth',
        block:'start'
      });
    }
  }

  function sheetHTML(){

    var s=stats();

    var h='<div class="sheet">'+
      '<div class="hd">'+
      '<div class="r">'+
      '<h2>জাম্প করুন</h2>'+
      '<button class="btn" id="sx">✕</button>'+
      '</div>'+
      '<div class="jf">'+
      '<input id="jn" type="number" inputmode="numeric" placeholder="প্রশ্ন নম্বর লিখুন">'+
      '<button class="btn primary" id="jg">যান</button>'+
      '</div>'+
      '<div class="sum">সঠিক '+bn(s.c)+
      ' · ভুল '+bn(s.w)+
      ' · বাকি '+bn(Q.length-s.c-s.w)+
      '</div></div><div class="bd">';

    if(topics.length>1){

      h+='<div class="grp">টপিক</div>'+
        '<div class="list" style="gap:6px">';

      topics.forEach(function(t,k){

        h+='<a class="item" style="padding:9px 12px" data-t="'+k+'">'+
          '<span class="tx">'+esc(t.t)+'</span>'+
          '</a>';
      });

      h+='</div>';
    }

    h+='<div class="grp">প্রশ্ন নম্বর</div>'+
      '<div class="grid">';

    Q.forEach(function(q,i){

      var a=ans[q.key];
      var cl=a===undefined?'':(a===q.answer?'c':'w');

      h+='<button class="'+cl+'" data-i="'+i+'">'+
        bn(q.num)+'</button>';
    });

    h+='</div>'+
      '<div class="tools">'+
      '<button class="btn" id="rs">↺ উত্তর রিসেট</button>'+
      '</div></div></div>';

    return h;
  }

  document.getElementById('jb').onclick=function(){

    sheet.innerHTML=sheetHTML();
    sheet.classList.add('open');

    sheet.onclick=function(e){

      var t=e.target;

      if(t===sheet||t.id==='sx'){
        sheet.classList.remove('open');
        return;
      }

      var b=t.closest('button[data-i]');

      if(b)return goto_('q'+b.dataset.i);

      var tp=t.closest('[data-t]');

      if(tp)return goto_('t'+tp.dataset.t);

      if(t.id==='jg'){

        var v=document.getElementById('jn').value;
        var i=-1;

        Q.forEach(function(q,k){
          if(String(q.num)===String(+v))i=k;
        });

        if(i<0){

          document.getElementById('jn').value='';
          document.getElementById('jn').placeholder=
            'এই নম্বর নেই (১–'+bn(Q.length)+')';

          return;
        }

        goto_('q'+i);
        return;
      }

      if(t.id==='rs'&&confirm('এই লেকচারের সব উত্তর মুছে ফেলবেন?')){

        ans={};
        lsSet(SK,ans);

        sheet.classList.remove('open');

        mcqPage(c,l,d,cr);
      }
    };

    sheet.onkeydown=function(e){

      if(e.key==='Enter'&&e.target.id==='jn'){
        document.getElementById('jg').click();
      }
    };
  };
}

/* ---------- boot ---------- */

getJSON('data/chapters.json').then(function(c){

  CFG=c;

  c.papers.forEach(function(p){

    p.chapters.forEach(function(ch){

      ch.lectures=ch.lectures||[];
      CH[ch.id]=ch;

    });
  });

  window.addEventListener('hashchange',route);

  route();

}).catch(function(e){
  loadErr(e);
});

})();