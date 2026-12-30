// Vídeo das 10h: mesma base do vídeo 1, com pergunta no fim
cenas[6]=(t,u,d,b)=>{grande('Qual seria o',235,82,'#fff',u,0);em(360,352,ent(u,d*.2,.45)*(1+.025*Math.sin(t*6)),()=>{cx(-285,-70,570,140,32,C.sol);txt('seu tema?',0,34,98,C.tinta,'center',900)});robo(360,868,1.36,t,{cor:C.coral,boca:b,be:.5-Math.sin(t*8)*.3,bd:-1-Math.sin(t*8)*.3,pulo:Math.max(0,Math.sin(t*4))*.18})};
