from django.core.management.base import BaseCommand
from django.contrib.auth.models import User as AuthUser
from esg.models import (
 Company, Framework, CanonicalDatapoint, FrameworkDatapoint,
 DatapointMapping, User as ESGUser,
)
class Command(BaseCommand):
 def handle(self,*args,**kwargs):
  company,_=Company.objects.get_or_create(slug='acme',defaults={'name':'Acme Sustainability Ltd.'})
  user,_=AuthUser.objects.get_or_create(username='demo'); user.set_password('demo123');user.save(); ESGUser.objects.get_or_create(auth_user=user,defaults={'company':company})
  fs={}
  for code,name,color in [('GRI','Global Reporting Initiative','#1565c0'),('BRSR','Business Responsibility & Sustainability Report','#2e7d32'),('SASB','Sustainability Accounting Standards Board','#9c27b0')]: fs[code],_=Framework.objects.get_or_create(code=code,defaults={'name':name,'color':color})
  common=[('Energy consumption','What is the total energy consumption during the reporting period?','decimal','kWh'),('GHG emissions','What are the organisation’s Scope 1 and Scope 2 greenhouse gas emissions?','decimal','tCO₂e'),('Water withdrawal','What is the total water withdrawn during the reporting period?','decimal','KL'),('Waste generated','What is the total waste generated during the reporting period?','decimal','tonnes'),('Employee diversity','Provide the percentage of women in the workforce.','decimal','%'),('Health and safety','Were there any work-related fatalities during the period?','yes_no',''),('Board diversity','What percentage of the board identifies as female?','decimal','%'),('Supplier assessment','Do you assess suppliers for ESG risks?','yes_no','')]
  unique={'GRI':[('Community investment','Describe your community investment initiatives.','text',''),('Collective bargaining','What percentage of employees are covered by collective bargaining?','decimal','%'),('Customer privacy','Describe material substantiated privacy complaints.','number',''),('Biodiversity','Describe impacts on biodiversity.','text','')],'BRSR':[('Product responsibility','Select your product responsibility rating.','dropdown',''),('Inclusive growth','Describe inclusive growth programmes.','text',''),('CSR spend','What was the CSR expenditure?','decimal','INR lakh'),('Governance policy','Describe the governance policy implementation.','text','')],'SASB':[('Cyber security','Upload the cyber security incident report.','file',''),('Data privacy','Number of data breaches reported.','number',''),('Business ethics','Do you maintain an anti-corruption policy?','yes_no',''),('Workforce turnover','What was the employee turnover rate?','decimal','%')]}
  refs={'GRI':['302-1','305-1','303-3','306-3','405-1','403-9','405-1b','308-1'],'BRSR':['P6 Energy','P6 Emissions','P6 Water','P2 Waste','P3 Diversity','P3 Safety','P1 Board','P2 Suppliers'],'SASB':['IF-EU-130a.1','IF-EU-110a.1','IF-EU-140a.1','IF-EU-150a.1','IF-EU-320a.1','IF-EU-540a.1','IF-EU-510a.1','IF-EU-430a.1']}
  for i,(name,q,t,u) in enumerate(common,1):
   cd,_=CanonicalDatapoint.objects.get_or_create(code=f'CD{i:03}',defaults={'name':name,'question_text':q,'answer_type':t,'unit':u,'options':['Low','Medium','High'] if t=='dropdown' else []})
   for code in fs:
    fd,_=FrameworkDatapoint.objects.get_or_create(framework=fs[code],reference=refs[code][i-1],defaults={'name':name});DatapointMapping.objects.get_or_create(framework_datapoint=fd,defaults={'canonical_datapoint':cd})
  n=9
  for code,items in unique.items():
   for name,q,t,u in items:
    cd,_=CanonicalDatapoint.objects.get_or_create(code=f'CD{n:03}',defaults={'name':name,'question_text':q,'answer_type':t,'unit':u,'options':['Low','Medium','High'] if t=='dropdown' else []});fd,_=FrameworkDatapoint.objects.get_or_create(framework=fs[code],reference=f'{code}-U{n}',defaults={'name':name});DatapointMapping.objects.get_or_create(framework_datapoint=fd,defaults={'canonical_datapoint':cd});n+=1
  self.stdout.write(self.style.SUCCESS('Seeded 20 canonical datapoints. Login: demo / demo123'))
