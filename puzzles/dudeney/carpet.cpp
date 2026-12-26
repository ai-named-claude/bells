// Dudeney 312, "The Five Crescents of Byzantium": the largest square carpet, laid at any angle, for every placing of five crescents that watches all 64 tiles.
//   carpet EPS [AREA]     only placings that a first pass (0.02) finds able to take a carpet near AREA or more; branch and bound; every printed value is a carpet that exists, and none for that placing is larger than value + EPS (side of the square)
// A square with half side t, centre c, turned by a in [0,90): it misses a unit tile exactly if one of four axes separates them, so with w = cos a + sin a, d = c - centre of tile
//   t <= max((|dx|-1/2)/w, (|dy|-1/2)/w, |du|-w/2, |dv|-w/2)     and for the edge of the board   t <= min(cx,8-cx,cy,8-cy)/w
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <queue>
#include <vector>
typedef uint64_t u64;
static double val(const std::vector<int>&T,double x,double y,double a,double hc,double ha,double*up){ // value at the point; *up: a bound for the box |x|,|y| +- hc, a +- ha
 double c=cos(a),s=sin(a),w=c+s,wl=std::max(1.0,w-ha),lo=std::min(std::min(x,8-x),std::min(y,8-y)),t=lo/w,u=(lo+hc)/wl;
 for(int q:T){double dx=x-(q%8+.5),dy=y-(q/8+.5),du=dx*c+dy*s,dv=dy*c-dx*s,D=sqrt(dx*dx+dy*dy);
  double b=std::max(std::max(fabs(dx),fabs(dy))-.5,0.0)/w,e=std::max(fabs(du),fabs(dv))-w/2;double m=std::max(b,e);
  double b2=std::max(std::max(fabs(dx),fabs(dy))+hc-.5,0.0)/wl,e2=std::max(fabs(du),fabs(dv))+hc*1.41421357+ha*(D+hc*1.4142136)-wl/2;t=std::min(t,m);u=std::min(u,std::max(b2,e2));}
 *up=u;return t;}
struct B{double up,x,y,a,hc,ha;bool operator<(const B&o)const{return up<o.up;}};
int main(int c,char**v){double eps=c>1?atof(v[1]):.02,want=c>2?atof(v[2]):0,fine=eps;if(want)eps=.02;u64 at[64];for(int q=0;q<64;q++){at[q]=0;for(int p=0;p<64;p++){int dx=p%8-q%8,dy=p/8-q/8;if(!dx||!dy||dx==dy||dx==-dy)at[q]|=1ull<<p;}}
 auto turn=[](int q,int g){int x=q%8,y=q/8;if(g&1)x=7-x;if(g&2)y=7-y;if(g&4)std::swap(x,y);return y*8+x;};
 std::map<std::vector<int>,int>fam;long all=0;for(int a=0;a<64;a++)for(int b=a+1;b<64;b++)for(int d=b+1;d<64;d++)for(int e=d+1;e<64;e++){u64 m=at[a]|at[b]|at[d]|at[e];for(int f=e+1;f<64;f++)if((m|at[f])==~0ull){all++;std::vector<int>best;for(int g=0;g<8;g++){std::vector<int>k{turn(a,g),turn(b,g),turn(d,g),turn(e,g),turn(f,g)};std::sort(k.begin(),k.end());if(best.empty()||k<best)best=k;}fam[best]++;}}
 printf("placings that watch every tile: %ld, families %zu\n",all,fam.size());
 struct R{double s;std::vector<int>k;double x,y,a;};std::vector<R>res;long boxes=0;
 for(int pass=0;pass<(want?2:1);pass++){std::map<std::vector<int>,int>now;if(!pass)now=fam;else{for(auto&r:res)if((r.s+.02)*(r.s+.02)>=want)now[r.k]=1;res.clear();eps=fine;}for(auto&[k,n]:now){(void)n;std::priority_queue<B>Q;const double P=M_PI/2;R r{0,k,0,0,0};for(int i=0;i<16;i++)for(int j=0;j<16;j++)for(int l=0;l<16;l++){B b;b.x=.25+i*.5;b.y=.25+j*.5;b.a=(l+.5)*P/16;b.hc=.25;b.ha=P/32;double t=val(k,b.x,b.y,b.a,b.hc,b.ha,&b.up);if(2*t>r.s)r={2*t,k,b.x,b.y,b.a};Q.push(b);}
  // good starting values: angle 0 and 45 degrees, centres on quarter tiles
  for(double a:{0.0,M_PI/4,atan(.5),atan(2.0),atan(1/3.),atan(3.0)})for(int i=1;i<64;i++)for(int j=1;j<64;j++){double u,t=val(k,i/8.,j/8.,a,0,0,&u);if(2*t>r.s)r={2*t,k,i/8.,j/8.,a};}
  while(!Q.empty()&&2*Q.top().up>r.s+eps){B b=Q.top();Q.pop();boxes++;for(int m=0;m<8;m++){B d=b;d.hc=b.hc/2;d.ha=b.ha/2;d.x+=m&1?d.hc:-d.hc;d.y+=m&2?d.hc:-d.hc;d.a+=m&4?d.ha:-d.ha;double t=val(k,d.x,d.y,d.a,d.hc,d.ha,&d.up);if(2*t>r.s)r={2*t,k,d.x,d.y,d.a};if(2*d.up>r.s+eps)Q.push(d);}}
  res.push_back(r);}}
 std::sort(res.begin(),res.end(),[](const R&a,const R&b){return a.s>b.s;});printf("%ld boxes; every side is right to %.4f\n",boxes,eps);
 std::map<long,int>h;for(auto&r:res)h[lround(r.s*r.s*10)]++;for(size_t i=0;i<res.size()&&i<25;i++){auto&r=res[i];printf("side %.4f area %.3f angle %.2f centre %.3f %.3f crescents",r.s,r.s*r.s,r.a*180/M_PI,r.x,r.y);for(int q:r.k)printf(" %c%d",'a'+q%8,q/8+1);printf("  (%d placings)\n",fam[r.k]);}
 for(auto it=h.rbegin();it!=h.rend();++it)printf("%.1f:%d ",it->first/10.,it->second);puts("");}
