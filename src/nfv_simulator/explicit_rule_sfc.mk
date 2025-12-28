
$(O)/SFCManager.o: SFCManager.cc
	@mkdir -p $(dir $@)
	$(CXX) -c $(CXXFLAGS) $(COPTS) -o $@ $<
