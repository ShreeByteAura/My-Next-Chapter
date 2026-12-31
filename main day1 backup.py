applications=[]
while True: 
    print("-----------------------------------")
    print("      SMART CARRER COMPANION")
    print("-----------------------------------")
    print("1.Add Internship")
    print("2.View Application")
    print("3.Update Application")
    print("4.Exit")
    print("5.Delete Application")
    choice=input("Enter your choice : ")
    print("You selected : ",choice)
    if choice=="1":
         print("-------------------")
         print("   ADD INTERNSHIP  ")
         print("-------------------")
         company=input("Enter company name : ").strip()
         role=input("Enter job role : ").strip()
         if company=="" or role=="":
              print("Company name and role cannot be empty!")
         else:
              status="Applied"
              applications.append({"Company":company,"Role":role,"Status":status})
              print("\nApplication added successfully!")
              print("Company : ",company)
              print("Role : ",role)
              print("Status : ",status)
    elif choice=="2":
         print("---------------------------")
         print("    YOUR APPLICATIONS    ")
         print("---------------------------")
         for app in applications:
           print("Company : ",app["Company"])
           print("Role : ",app["Role"])
           print("Status : ",app["Status"])
           print("---------------------------")
    elif choice=="3":
         print("---------------------------")
         print("     UPDATE APPLICATION")
         print("---------------------------")
         company_name=input("Enter company name : ")
         found=False
         for app in applications:
              if app["Company"].lower()==company_name.lower():
                   print("1.Applied")
                   print("2.Interview")
                   print("3.Selected")
                   print("4.Rejected")
                   new_status=input("Enter new status : ")
                   if new_status=="1":
                        app["Status"]="Applied"
                   elif new_status=="2":
                        app["Status"]="Interview"
                   elif new_status=="3":
                        app["Status"]="Selected"
                   elif new_status=="4":
                        app["Status"]="Rejected"
                   else:
                        print("Invalid status!")
                        break
                   print("Status updated successfully!")
                   found=True
                   break
         if found==False:
               print("Application not found!")
              
    elif choice=="4":
         print("Exiting...")
         break
    elif choice=="5":
         company_name=input("Enter company name to delete: ")
         found=False
         for app in applications:
              if app["Company"].lower()==company_name.lower():
                   applications.remove(app)
                   found=True
                   print("Application deleted successfully!")
         if found==False:
              print("Application not found!")
    else:
         print("Invalid choice! Please select 1 to 5.")
       

